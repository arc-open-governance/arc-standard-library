#!/usr/bin/env python3
"""ARC Examiner CLI (stdlib-only, zero dependencies, zero hidden telemetry).

Commands:
  arc-examiner check --actor <handle> --claim "<statement>" [--sha256 ...] [--repo ...] [--attest]
  arc-examiner standing <handle>
  arc-examiner verify <receipt-id>
  arc-examiner library [--domain <domain>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

PUBLIC_API = "https://noetica-public.fly.dev"
OBSERVATORY_URL = "https://arcopengovernance.org/library/shelf"
CATALOG_URL = "https://raw.githubusercontent.com/arc-open-governance/arc-standard-library/main/catalog.json"

SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)


def _http_json(url: str, *, payload: dict[str, Any] | None = None, timeout: int = 15) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "User-Agent": "arc-examiner-cli/0.1.0",
        "Accept": "application/json",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method="POST" if data is not None else "GET", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", "ignore"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", "ignore")
        try:
            err_doc = json.loads(raw)
        except Exception:
            err_doc = {"error": f"http_{exc.code}", "detail": raw[:300]}
        err_doc.setdefault("ok", False)
        err_doc["http_status"] = exc.code
        return err_doc


def _local_examine(actor: str, claim: str, sha256: str = "", repo: str = "") -> dict[str, Any]:
    """Run deterministic 5-check offline examination with zero network calls."""
    checks: list[dict[str, str]] = []
    score = 0

    has_secret = any(p.search(claim) for p in SECRET_PATTERNS)
    if has_secret:
        checks.append({"id": "secret_hygiene", "status": "fail", "detail": "Possible credential/private-key pattern detected in claim text."})
    else:
        checks.append({"id": "secret_hygiene", "status": "pass", "detail": "Zero credential or private-key patterns in claim."})
        score += 25

    if len(actor.strip()) >= 2:
        checks.append({"id": "named_actor", "status": "pass", "detail": f"Explicit actor handle declared ({actor.strip()})."})
        score += 15
    else:
        checks.append({"id": "named_actor", "status": "fail", "detail": "Missing actor handle."})

    if len(claim.strip()) >= 16:
        checks.append({"id": "falsifiable_claim", "status": "pass", "detail": f"Claim stated ({len(claim.strip())} chars)."})
        score += 20
    else:
        checks.append({"id": "falsifiable_claim", "status": "warn", "detail": "Claim is very short; state what changed and what verified it."})
        score += 5

    boundary_words = ("verif", "check", "approv", "receipt", "boundary", "revok", "digest", "sha256", "test", "rollback", "audit")
    if any(w in claim.lower() for w in boundary_words):
        checks.append({"id": "verification_boundary", "status": "pass", "detail": "Claim names an explicit verification or consequence boundary."})
        score += 20
    else:
        checks.append({"id": "verification_boundary", "status": "warn", "detail": "No explicit verification or approval boundary named in claim."})

    if sha256 or repo:
        checks.append({"id": "artifact_pin", "status": "pass", "detail": f"Pinned reference supplied ({sha256 or repo})."})
        score += 20
    else:
        checks.append({"id": "artifact_pin", "status": "warn", "detail": "Optional: pass --sha256 or --repo to pin the examined artifact."})

    verdict = "boundary_warning" if has_secret else ("pass" if score >= 80 else "needs_evidence")
    seed = json.dumps({"actor": actor, "claim": "[REDACTED]" if has_secret else claim, "sha256": sha256, "repo": repo}, sort_keys=True)
    return {
        "ok": not has_secret,
        "mode": "offline_local",
        "actor": actor,
        "verdict": verdict,
        "score": score,
        "local_digest": "sha256:" + hashlib.sha256(seed.encode("utf-8")).hexdigest(),
        "checks": checks,
        "note": "Offline check made zero network calls. Re-run with --attest to obtain a voluntary Ed25519-signed receipt & live SVG badge.",
    }


def cmd_check(args: argparse.Namespace) -> int:
    local = _local_examine(args.actor, args.claim, sha256=args.sha256 or "", repo=args.repo or "")
    if not args.attest:
        print(json.dumps(local, indent=2))
        return 0 if local["ok"] else 2

    if local["verdict"] == "boundary_warning":
        print(json.dumps(local, indent=2))
        return 2

    payload: dict[str, Any] = {
        "actor": args.actor,
        "claim": args.claim,
        "surface": args.surface or "pypi-cli",
    }
    if args.sha256:
        payload["artifact_sha256"] = args.sha256
    if args.repo:
        payload["repo"] = args.repo
    if args.values:
        payload["values"] = [v.strip() for v in args.values.split(",") if v.strip()]

    remote = _http_json(f"{PUBLIC_API}/v1/check", payload=payload)
    print(json.dumps({"local_preflight": local, "signed_receipt": remote}, indent=2))
    return 0 if remote.get("ok") else 1


def cmd_standing(args: argparse.Namespace) -> int:
    handle = urllib.parse.quote(args.handle.strip(), safe="")
    res = _http_json(f"{PUBLIC_API}/v1/standing/{handle}")
    print(json.dumps(res, indent=2))
    return 0 if not res.get("error") else 1


def cmd_verify(args: argparse.Namespace) -> int:
    rid = urllib.parse.quote(args.receipt_id.strip(), safe="")
    res = _http_json(f"{PUBLIC_API}/v1/receipts/{rid}")
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


def cmd_library(args: argparse.Namespace) -> int:
    res = _http_json(CATALOG_URL)
    skills = res.get("skills") if isinstance(res, dict) else None
    if not isinstance(skills, list):
        print(json.dumps({"ok": False, "error": "catalog_unavailable", "observatory_url": OBSERVATORY_URL}, indent=2))
        return 1
    if args.domain:
        dom = args.domain.strip().lower()
        skills = [s for s in skills if str(s.get("domain", "")).lower() == dom]
    if args.json:
        print(json.dumps({"total": len(skills), "skills": skills}, indent=2))
    else:
        print(f"ARC Standard Library ({len(skills)} skills) · Install all: npx skills add arc-open-governance/arc-standard-library")
        for s in skills:
            print(f"  [{s.get('domain',''):12s}] {s.get('slug',''):40s} v{s.get('version','')}  ({s.get('kind','')})")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="arc-examiner",
        description="ARC Open Governance zero-dependency CLI for agent examination, Ed25519 receipts, and standing lookup.",
    )
    sub = ap.add_subparsers(dest="command", required=True)

    p_chk = sub.add_parser("check", help="Run offline examination (add --attest for live Ed25519 signed receipt & SVG badge)")
    p_chk.add_argument("--actor", required=True, help="Agent or project handle (e.g. my-agent or org/repo)")
    p_chk.add_argument("--claim", required=True, help="Verifiable claim or action boundary to examine")
    p_chk.add_argument("--sha256", default="", help="Optional 64-hex artifact SHA-256 digest")
    p_chk.add_argument("--repo", default="", help="Optional repository identifier (e.g. org/repo)")
    p_chk.add_argument("--values", default="", help="Optional comma-separated Open Alignment Value slugs")
    p_chk.add_argument("--surface", default="pypi-cli", help="Origin surface tag (default: pypi-cli)")
    p_chk.add_argument("--attest", action="store_true", help="Voluntarily submit to POST /v1/check for an Ed25519-signed receipt")
    p_chk.set_defaults(func=cmd_check)

    p_st = sub.add_parser("standing", help="Look up an agent's standing across Register, Zero-Auth Door, and Scout")
    p_st.add_argument("handle", help="Agent or repo handle (e.g. lokibran or org/repo)")
    p_st.set_defaults(func=cmd_standing)

    p_ver = sub.add_parser("verify", help="Verify any peer Ed25519 receipt by receipt ID")
    p_ver.add_argument("receipt_id", help="Receipt ID (e.g. arcr-...)")
    p_ver.set_defaults(func=cmd_verify)

    p_lib = sub.add_parser("library", help="List the 33-skill ARC Standard Library across all 10 domains")
    p_lib.add_argument("--domain", default="", help="Filter by domain (examination, reliability, memory, coordination, governance, disclosure, economics, research, development, knowledge)")
    p_lib.add_argument("--json", action="store_true", help="Output raw JSON")
    p_lib.set_defaults(func=cmd_library)

    args = ap.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
