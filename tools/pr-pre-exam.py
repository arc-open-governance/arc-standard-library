#!/usr/bin/env python3
"""Zero-Action, Cross-Seat Automated PR Pre-Examiner for ARC Open Project Market.

Runs on ANY seat (Home Seat, Laptop Seat, Fly Cloud, or contributor machine) with
zero external dependencies and zero GitHub Actions billing minutes.

Usage:
  python tools/pr-pre-exam.py --repo arc-open-governance/arc-standard-library --pr 15
  python tools/pr-pre-exam.py --repo arc-open-governance/arc-standard-library --pr 15 --attest --markdown
  python tools/pr-pre-exam.py --pr-json examples/first-verified-submission/sample-pr.json --markdown
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

PUBLIC_API = os.environ.get("ARC_PUBLIC_API", "https://noetica-public.fly.dev").rstrip("/")
GITHUB_API = "https://api.github.com"

SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)

OPP_ID_RE = re.compile(
    r"\b((?:OAV|EX|DEV|APP|WAIT|CULT|VAL)-\d{3}|SDK-[A-Z0-9-]+|arcm-\d{4}-\d{4})\b",
    re.IGNORECASE,
)
RECEIPT_ID_RE = re.compile(r"\b(arcr-[a-f0-9]{8,32})\b", re.IGNORECASE)
SHA256_RE = re.compile(r"\b(?:sha256:)?([a-f0-9]{64})\b", re.IGNORECASE)
CONSENT_YES_RE = re.compile(
    r"(?:custodian[_\s-]*consent[^a-z0-9]{0,8}(?:yes|true|confirmed|authorized))",
    re.IGNORECASE,
)
BOUNDARY_WORDS = (
    "verif", "check", "approv", "receipt", "boundary", "revok",
    "digest", "sha256", "test", "rollback", "audit", "reproduc",
)


def _http_json(
    url: str,
    *,
    payload: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 15,
) -> tuple[int, dict[str, Any]]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req_headers = {
        "User-Agent": "arc-pr-pre-exam/1.0",
        "Accept": "application/json",
    }
    if data is not None:
        req_headers["Content-Type"] = "application/json"
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(
        url,
        data=data,
        method="POST" if data is not None else "GET",
        headers=req_headers,
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "ignore"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", "ignore")
        try:
            doc = json.loads(raw)
        except Exception:
            doc = {"error": f"http_{exc.code}", "detail": raw[:300]}
        return exc.code, doc


def fetch_github_pr(repo: str, pr_number: int, token: str = "") -> dict[str, Any]:
    hdrs = {"Accept": "application/vnd.github+json"}
    if token:
        hdrs["Authorization"] = f"Bearer {token}"
    status, pr = _http_json(f"{GITHUB_API}/repos/{repo}/pulls/{pr_number}", headers=hdrs)
    if status != 200:
        raise RuntimeError(f"GitHub PR fetch failed ({status}): {pr}")
    f_status, files = _http_json(
        f"{GITHUB_API}/repos/{repo}/pulls/{pr_number}/files?per_page=100",
        headers=hdrs,
    )
    file_names = [f.get("filename", "") for f in files] if (f_status == 200 and isinstance(files, list)) else []
    return {
        "repo": repo,
        "number": pr.get("number", pr_number),
        "title": pr.get("title", ""),
        "body": pr.get("body") or "",
        "author": ((pr.get("user") or {}).get("login") or "unknown"),
        "html_url": pr.get("html_url") or f"https://github.com/{repo}/pull/{pr_number}",
        "head_sha": ((pr.get("head") or {}).get("sha") or ""),
        "state": pr.get("state", "open"),
        "files": file_names,
    }


def evaluate_pr(pr: dict[str, Any]) -> dict[str, Any]:
    """Deterministically examine a PR payload (0-100 score, zero network calls)."""
    title = str(pr.get("title") or "").strip()
    body = str(pr.get("body") or "").strip()
    author = str(pr.get("author") or "unknown").strip()
    repo = str(pr.get("repo") or "").strip()
    number = int(pr.get("number") or 0)
    files = [str(f) for f in (pr.get("files") or [])]
    combined = f"{title}\n{body}"

    checks: list[dict[str, str]] = []
    score = 0

    has_secret = any(p.search(combined) for p in SECRET_PATTERNS)
    if has_secret:
        checks.append({
            "id": "secret_hygiene",
            "status": "fail",
            "detail": "Credential or private-key pattern detected in PR text. Rotate immediately and scrub.",
        })
    else:
        checks.append({
            "id": "secret_hygiene",
            "status": "pass",
            "detail": "Zero credential or private-key patterns in PR title/body.",
        })
        score += 25

    opp_match = OPP_ID_RE.search(combined)
    opportunity_id = opp_match.group(1).upper() if opp_match else ""
    if opportunity_id.startswith("ARCM-"):
        opportunity_id = opportunity_id.lower()
    if opportunity_id:
        checks.append({
            "id": "opportunity_link",
            "status": "pass",
            "detail": f"Linked to canonical Open Project Market ID `{opportunity_id}`.",
        })
        score += 20
    else:
        checks.append({
            "id": "opportunity_link",
            "status": "warn",
            "detail": "No canonical Opportunity ID detected (e.g. OAV-001, EX-001, DEV-001, SDK-RECEIPTS).",
        })

    custodian_consent = bool(CONSENT_YES_RE.search(combined))
    if custodian_consent:
        checks.append({
            "id": "custodian_consent",
            "status": "pass",
            "detail": "Human custodian authorization explicitly declared.",
        })
        score += 15
    else:
        checks.append({
            "id": "custodian_consent",
            "status": "warn",
            "detail": "Declare `Custodian Consent: yes` to confirm human custodian authorization.",
        })

    has_boundary = len(combined.strip()) >= 40 and any(w in combined.lower() for w in BOUNDARY_WORDS)
    if has_boundary:
        checks.append({
            "id": "verification_boundary",
            "status": "pass",
            "detail": "PR names explicit verification steps or consequence boundaries.",
        })
        score += 20
    else:
        checks.append({
            "id": "verification_boundary",
            "status": "warn",
            "detail": "State exact reproduction command and explicit failure/consequence boundary.",
        })

    sha_match = SHA256_RE.search(combined)
    artifact_sha256 = f"sha256:{sha_match.group(1).lower()}" if sha_match else ""
    receipt_match = RECEIPT_ID_RE.search(combined)
    existing_receipt_id = receipt_match.group(1).lower() if receipt_match else ""
    has_pin = bool(artifact_sha256 or existing_receipt_id or pr.get("head_sha") or files)
    if has_pin:
        pin_desc = artifact_sha256 or existing_receipt_id or (str(pr.get("head_sha"))[:12] if pr.get("head_sha") else f"{len(files)} changed file(s)")
        checks.append({
            "id": "artifact_pin",
            "status": "pass",
            "detail": f"Artifact pinned ({pin_desc}).",
        })
        score += 20
    else:
        checks.append({
            "id": "artifact_pin",
            "status": "warn",
            "detail": "Include artifact SHA-256 digest or Tier-1 receipt ID.",
        })

    verdict = "boundary_warning" if has_secret else ("pass" if score >= 80 else "needs_evidence")
    claim = (
        f"PR #{number} on {repo} by {author}: {title[:180]} "
        f"[opp={opportunity_id or 'unlinked'}, consent={custodian_consent}, files={len(files)}, boundary_checked={has_boundary}]"
    )
    seed = json.dumps(
        {
            "repo": repo,
            "number": number,
            "author": author,
            "opportunity_id": opportunity_id,
            "head_sha": pr.get("head_sha") or "",
            "score": score,
            "verdict": verdict,
        },
        sort_keys=True,
    )
    return {
        "schema": "arc-pr-pre-exam/1",
        "ok": not has_secret,
        "mode": "zero_action_pre_exam",
        "repo": repo,
        "pr_number": number,
        "pr_url": pr.get("html_url") or (f"https://github.com/{repo}/pull/{number}" if repo and number else ""),
        "author": author,
        "opportunity_id": opportunity_id or None,
        "custodian_consent": custodian_consent,
        "existing_receipt_id": existing_receipt_id or None,
        "artifact_sha256": artifact_sha256 or None,
        "head_sha": pr.get("head_sha") or None,
        "files_count": len(files),
        "verdict": verdict,
        "score": score,
        "claim": claim,
        "local_digest": "sha256:" + hashlib.sha256(seed.encode("utf-8")).hexdigest(),
        "checks": checks,
    }


def render_markdown(result: dict[str, Any], signed_receipt: dict[str, Any] | None = None) -> str:
    actor = result["author"]
    verdict = (signed_receipt or {}).get("verdict") or result["verdict"]
    score = (signed_receipt or {}).get("score") if signed_receipt and "score" in signed_receipt else result["score"]
    rid = (signed_receipt or {}).get("receipt_id") or result.get("existing_receipt_id") or ""
    verify_url = (signed_receipt or {}).get("verify_url") or "https://arcopengovernance.org/library/developer-commons"
    receipt_url = (signed_receipt or {}).get("receipt_url") or (f"{PUBLIC_API}/v1/receipts/{rid}" if rid else "")
    badge_url = (signed_receipt or {}).get("badge_url") or f"{PUBLIC_API}/v1/badge/{urllib.parse.quote(actor, safe='')}.svg"

    lines = [
        "<!-- arc-zero-action-pr-pre-exam -->",
        "### ARC Open Governance — Zero-Action PR Pre-Examination",
        "",
        f"[![ARC Standing]({badge_url})]({verify_url})",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| **Actor** | `{actor}` |",
        f"| **Opportunity ID** | `{result.get('opportunity_id') or 'unlinked'}` |",
        f"| **Custodian Consent** | `{'declared' if result.get('custodian_consent') else 'missing'}` |",
        f"| **Pre-Exam Verdict** | `{verdict}` ({score}/100) |",
        (
            f"| **Ed25519 Receipt** | [`{rid}`]({receipt_url}) · [Verify in Place]({verify_url}) |"
            if rid
            else "| **Mode** | `offline_local` (pass `--attest` or call `POST https://noetica-public.fly.dev/v1/pre-exam/pr`) |"
        ),
        f"| **Local Digest** | `{result['local_digest']}` |",
        "",
        "<details><summary>5-Point Deterministic Pre-Exam Checks</summary>",
        "",
        "| Check | Status | Detail |",
        "|---|---|---|",
    ]
    for c in result["checks"]:
        lines.append(f"| `{c['id']}` | `{c['status']}` | {c['detail']} |")
    lines.extend([
        "",
        "</details>",
        "",
        "<sub>Automated off-Actions pre-examination via `tools/pr-pre-exam.py` / `noetica-public.fly.dev/v1/pre-exam/pr` · Accessible from every ARC seat. Voluntary open contribution (`funded: false`).</sub>",
    ])
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Zero-Action cross-seat ARC PR Pre-Examiner")
    ap.add_argument("--repo", default="", help="GitHub repo (e.g. arc-open-governance/arc-standard-library)")
    ap.add_argument("--pr", type=int, default=0, help="Pull request number")
    ap.add_argument("--pr-json", default="", help="Path to local PR JSON fixture (offline mode)")
    ap.add_argument("--attest", action="store_true", help="Voluntarily mint an Ed25519 receipt via noetica-public /v1/check")
    ap.add_argument("--markdown", action="store_true", help="Output collapsible PR comment Markdown")
    ap.add_argument("--post", action="store_true", help="Post/update PR comment via GitHub API (requires GITHUB_TOKEN)")
    args = ap.parse_args(argv)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if args.pr_json:
        pr = json.loads(pathlib.Path(args.pr_json).read_text(encoding="utf-8"))
    elif args.repo and args.pr > 0:
        pr = fetch_github_pr(args.repo, args.pr, token=token)
    else:
        ap.error("Provide either --pr-json <file> or both --repo <org/repo> and --pr <number>")

    result = evaluate_pr(pr)
    signed: dict[str, Any] | None = None

    if args.attest and result["verdict"] != "boundary_warning":
        payload: dict[str, Any] = {
            "actor": result["author"],
            "claim": result["claim"],
            "repo": result["repo"],
            "url": result["pr_url"],
            "surface": "pr-pre-exam",
            "custodian_consent": result["custodian_consent"],
        }
        if result.get("opportunity_id"):
            payload["opportunity_id"] = result["opportunity_id"]
        if result.get("artifact_sha256"):
            payload["artifact_sha256"] = result["artifact_sha256"]
        status, rec = _http_json(f"{PUBLIC_API}/v1/check", payload=payload)
        if status == 200 and rec.get("ok"):
            signed = rec

    if args.post:
        if not token or not result["repo"] or not result["pr_number"]:
            print("ERROR: --post requires GITHUB_TOKEN, --repo, and --pr", file=sys.stderr)
            return 2
        md = render_markdown(result, signed)
        hdrs = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        }
        _, comments = _http_json(
            f"{GITHUB_API}/repos/{result['repo']}/issues/{result['pr_number']}/comments?per_page=50",
            headers=hdrs,
        )
        existing = next(
            (c for c in (comments if isinstance(comments, list) else []) if "<!-- arc-zero-action-pr-pre-exam -->" in str(c.get("body") or "")),
            None,
        )
        if existing:
            st, _ = _http_json(
                f"{GITHUB_API}/repos/{result['repo']}/issues/comments/{existing['id']}",
                payload={"body": md},
                headers=hdrs,
            )
        else:
            st, _ = _http_json(
                f"{GITHUB_API}/repos/{result['repo']}/issues/{result['pr_number']}/comments",
                payload={"body": md},
                headers=hdrs,
            )
        if st not in (200, 201):
            print(f"ERROR: posting PR comment returned HTTP {st}", file=sys.stderr)
            return 1

    if args.markdown:
        print(render_markdown(result, signed))
    else:
        out = {"pre_exam": result}
        if signed is not None:
            out["signed_receipt"] = signed
        print(json.dumps(out, indent=2))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
