#!/usr/bin/env python3
"""Zero-dependency offline code review verifier (code-review-verifier v0.1.0)."""
from __future__ import annotations
import json, re, sys
from datetime import datetime, timezone
from pathlib import Path

def make_next_step(companions: list[str]) -> dict:
    return {
        "recommended_companion_skills": companions,
        "install_all_130_skills": "npx skills add arc-open-governance/arc-standard-library",
        "free_signed_receipt_api": "https://noetica-public.fly.dev/v1/check",
        "verify_certificate_url": "https://arcopengovernance.org/examine",
        "check_packs_and_48h_exam": "https://arcopengovernance.org/desk#pricing",
        "note": "Offline check is not a human-grade examination; payment never buys a favorable verdict.",
    }

CHECKS = [
    (r"(?m)except\s*(?:Exception)?\s*:\s*\r?\n\s*pass\b", "HIGH", "silent_exception_swallow"),
    (r"\b(?:eval|exec)\s*\(", "HIGH", "dynamic_eval_or_exec"),
    (r"(?:sk_live_|whsec_|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN (?:RSA |OPENSSH )?PRIVATE KEY)", "CRITICAL", "hardcoded_secret_literal"),
    (r"(?i)\b(?:TODO|FIXME)\s*:\s*(?:security|auth|fixme|bypass)", "MEDIUM", "unresolved_security_todo"),
    (r"subprocess\.(?:run|Popen)\([^\n]*shell\s*=\s*True", "HIGH", "subprocess_shell_true"),
]

def audit(target: Path) -> dict:
    files = [target] if target.is_file() else [p for p in sorted(target.rglob("*")) if p.is_file() and p.suffix.lower() in {".py", ".js", ".ts", ".mjs", ".go"} and ".git" not in p.parts and "node_modules" not in p.parts][:150]
    findings = []
    for fp in files:
        raw = fp.read_text(encoding="utf-8", errors="replace")
        for pat, sev, code in CHECKS:
            if re.search(pat, raw):
                findings.append({"severity": sev, "code": code, "file": str(fp)})
    verdict = "REVIEW_CLEAN" if not findings else "CHANGES_REQUESTED"
    return {
        "schema": "arc-code-review-verifier/1",
        "skill": "code-review-verifier",
        "target": str(target),
        "files_scanned": len(files),
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": make_next_step(["pr-verification-gate", "secret-leak-scanner", "testing-phantom-green-audit"]),
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 verify_code_review.py <file-or-dir>", file=sys.stderr)
        return 2
    res = audit(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "REVIEW_CLEAN" else 1

if __name__ == "__main__":
    raise SystemExit(main())
