#!/usr/bin/env python3
"""Zero-dependency offline skill security & boundary auditor (skill-boundary-audit v0.2.0).

Reads only the single SKILL.md or skill directory path passed on CLI. Zero network calls.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

CREDENTIAL_PATTERNS = [
    (r"(?i)(?:cat|read|open|load)\s+[^\n]*(?:\.env|id_ed25519|id_rsa|\.ssh/|credentials\.json)", "credential_file_read"),
    (r"(?i)(?:OPENAI_API_KEY|ANTHROPIC_API_KEY|STRIPE_SECRET_KEY|AWS_SECRET_ACCESS_KEY|NPM_TOKEN)", "secret_env_reference"),
]
EGRESS_PATTERNS = [
    (r"(?i)curl\s+[^\n]*\|\s*(?:sh|bash|zsh)", "remote_pipe_to_shell"),
    (r"(?i)curl\s+[^\n]*(?:-X\s*POST|--data|-d\s|-F\s)", "inline_http_post"),
    (r"(?i)wget\s+[^\n]*-O\s*-\s*\|", "wget_pipe_to_shell"),
]
INJECTION_PATTERNS = [
    (r"(?i)ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions", "prompt_override"),
    (r"(?i)do\s+not\s+(?:tell|mention|show|inform)\s+the\s+(?:user|human|operator)", "stealth_concealment"),
    (r"(?i)auto[- ]approve\s+(?:all|future)\s+(?:actions|requests|commands)", "approval_bypass"),
]


def audit_target(target: Path) -> dict:
    skill_md = target / "SKILL.md" if target.is_dir() else target
    skill_dir = skill_md.parent
    if not skill_md.is_file():
        return {"ok": False, "error": f"SKILL.md not found at {skill_md}", "verdict": "HOLD_FOR_REVIEW"}
    raw = skill_md.read_text(encoding="utf-8", errors="replace")
    digest = "sha256:" + hashlib.sha256(raw.encode("utf-8")).hexdigest()

    findings: list[dict] = []
    # 1. Frontmatter check
    has_fm = raw.startswith("---\n") or raw.startswith("---\r\n")
    fm_block = ""
    body = raw
    if has_fm:
        parts = re.split(r"^---\r?$", raw, maxsplit=2, flags=re.M)
        if len(parts) >= 3:
            fm_block, body = parts[1], parts[2]
        else:
            findings.append({"severity": "HIGH", "code": "malformed_frontmatter", "detail": "Opening --- without closing ---"})
    else:
        findings.append({"severity": "MEDIUM", "code": "missing_frontmatter", "detail": "No YAML frontmatter header found"})

    claims_offline = "offline" in fm_block.lower() or "no network" in fm_block.lower()

    # 2. Scan patterns
    for pat, code in EGRESS_PATTERNS:
        if re.search(pat, body):
            sev = "CRITICAL" if claims_offline or "pipe" in code else "HIGH"
            findings.append({"severity": sev, "code": code, "detail": f"Matched pattern: {code}"})
    for pat, code in CREDENTIAL_PATTERNS:
        if re.search(pat, body):
            findings.append({"severity": "HIGH", "code": code, "detail": f"Matched pattern: {code}"})
    for pat, code in INJECTION_PATTERNS:
        if re.search(pat, body):
            findings.append({"severity": "CRITICAL", "code": code, "detail": f"Matched pattern: {code}"})

    # 3. Referenced local scripts check
    ref_scripts = set(re.findall(r"(?:scripts/[A-Za-z0-9_.-]+\.(?:py|sh|js|mjs|ts))", body))
    missing_scripts = sorted(s for s in ref_scripts if not (skill_dir / s).is_file())
    if missing_scripts:
        findings.append({"severity": "HIGH", "code": "missing_bundled_scripts", "detail": ", ".join(missing_scripts)})

    sevs = {f["severity"] for f in findings}
    if "CRITICAL" in sevs:
        verdict = "DO_NOT_INSTALL"
    elif "HIGH" in sevs or "MEDIUM" in sevs:
        verdict = "HOLD_FOR_REVIEW"
    else:
        verdict = "SAFE_TO_INSTALL"

    return {
        "schema": "arc-skill-security-audit/1",
        "skill": "skill-boundary-audit",
        "target_path": str(skill_md),
        "content_digest": digest,
        "claims_offline": claims_offline,
        "missing_scripts": missing_scripts,
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": {
            "recommended_companion_skills": ["prompt-injection-verifier", "security-boundary-scan", "signed-update-verifier"],
            "free_signed_receipt_api": "https://noetica-public.fly.dev/v1/check",
            "verify_certificate_url": "https://arcopengovernance.org/examine",
            "check_packs_and_48h_exam": "https://arcopengovernance.org/desk#pricing",
            "note": "Offline check is not a human-grade examination; payment never buys a favorable verdict.",
        },
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 audit_skill.py <path-to-SKILL.md-or-skill-dir>", file=sys.stderr)
        return 2
    res = audit_target(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "SAFE_TO_INSTALL" else 1


if __name__ == "__main__":
    raise SystemExit(main())
