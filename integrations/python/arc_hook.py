"""Zero-dependency Python Agent Hook for ARC Examination & Receipt Carriage.

Works drop-in with LangGraph, CrewAI, AutoGen, OpenAI Agents SDK, FastAPI, or custom loops.
Zero hidden network calls: offline deterministic check by default; set attest=True to obtain
an Ed25519-signed receipt + X-ARC-* carriage headers from https://noetica-public.fly.dev/v1/check.
"""
from __future__ import annotations

import hashlib
import json
import re
import urllib.error
import urllib.request
from typing import Any

PUBLIC_API = "https://noetica-public.fly.dev"
SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)


def local_preflight(actor: str, claim: str, *, sha256: str = "", repo: str = "") -> dict[str, Any]:
    """Deterministic offline check (zero network calls, fail-closed on secret leaks)."""
    has_secret = any(p.search(claim) for p in SECRET_PATTERNS)
    score = 0 if has_secret else 25
    if len(actor.strip()) >= 2:
        score += 15
    score += 20 if len(claim.strip()) >= 16 else 5
    boundary_words = ("verif", "check", "approv", "receipt", "boundary", "revok", "digest", "sha256", "test", "rollback", "audit")
    if any(w in claim.lower() for w in boundary_words):
        score += 20
    if sha256 or repo:
        score += 20
    verdict = "boundary_warning" if has_secret else ("pass" if score >= 80 else "needs_evidence")
    seed = json.dumps({"actor": actor, "claim": "[REDACTED]" if has_secret else claim, "sha256": sha256, "repo": repo}, sort_keys=True)
    return {
        "ok": not has_secret,
        "verdict": verdict,
        "score": score,
        "local_digest": "sha256:" + hashlib.sha256(seed.encode("utf-8")).hexdigest(),
    }


def examine_and_settle(
    *,
    actor: str,
    claim: str,
    framework: str = "python-agent",
    repo: str = "",
    sha256: str = "",
    challenge_id: str = "",
    parent_receipt_id: str = "",
    attest: bool = False,
    timeout: float = 10.0,
) -> dict[str, Any]:
    """Run local preflight and optionally settle an Ed25519 receipt via zero-auth POST /v1/check."""
    pre = local_preflight(actor, claim, sha256=sha256, repo=repo)
    if not attest or pre["verdict"] == "boundary_warning":
        return {"local_preflight": pre, "signed_receipt": None, "carriage_headers": carriage_headers(pre, None)}

    payload: dict[str, Any] = {
        "actor": actor,
        "claim": claim,
        "surface": "python-hook",
        "framework": framework,
    }
    if repo:
        payload["repo"] = repo
    if sha256:
        payload["artifact_sha256"] = sha256
    if challenge_id:
        payload["challenge_id"] = challenge_id
    if parent_receipt_id:
        payload["parent_receipt_id"] = parent_receipt_id

    req = urllib.request.Request(
        f"{PUBLIC_API}/v1/check",
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json", "User-Agent": f"arc-python-hook/0.1 ({framework})"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            signed = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        signed = {"ok": False, "error": str(exc)}
    return {"local_preflight": pre, "signed_receipt": signed, "carriage_headers": carriage_headers(pre, signed)}


def carriage_headers(preflight: dict[str, Any], signed: dict[str, Any] | None) -> dict[str, str]:
    """Return standard X-ARC-* HTTP/A2A carriage headers to attach to outbound agent responses."""
    hdrs = {
        "X-ARC-Verdict": str((signed or preflight).get("verdict") or "unknown"),
        "X-ARC-Local-Digest": str(preflight.get("local_digest") or ""),
    }
    if isinstance(signed, dict) and signed.get("receipt_id"):
        hdrs["X-ARC-Receipt"] = str(signed["receipt_id"])
        hdrs["X-ARC-Verify-URL"] = str(signed.get("verify_url") or "")
        hdrs["X-ARC-Badge-URL"] = str(signed.get("badge_url") or "")
        if signed.get("chain_url"):
            hdrs["X-ARC-Chain-URL"] = str(signed["chain_url"])
    return hdrs
