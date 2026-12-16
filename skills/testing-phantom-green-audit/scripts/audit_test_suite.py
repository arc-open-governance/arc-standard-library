#!/usr/bin/env python3
"""Zero-dependency offline test suite phantom-green auditor (testing-phantom-green-audit v0.1.0)."""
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

TRAPS = [
    (r"\b(?:it|test|describe)\.only\s*\(", "CRITICAL", "focused_only_hides_suite"),
    (r"(?:@pytest\.mark\.skip|@unittest\.skip|(?:it|test)\.skip\s*\()", "MEDIUM", "skipped_tests_present"),
    (r"(?m)^\s*assert\s+True\s*$", "HIGH", "noop_assert_true"),
]

def audit(target: Path) -> dict:
    findings = []
    if target.is_file() and target.suffix.lower() == ".json":
        d = json.loads(target.read_text(encoding="utf-8"))
        passed = int(d.get("passed", 0))
        failed = int(d.get("failed", 0))
        skipped = int(d.get("skipped", 0))
        if failed > 0:
            findings.append({"severity": "CRITICAL", "code": "failing_tests", "failed": failed})
        if passed == 0:
            findings.append({"severity": "CRITICAL", "code": "zero_tests_executed_phantom_green", "passed": 0, "skipped": skipped})
        if skipped > 0 and passed > 0 and skipped >= passed:
            findings.append({"severity": "HIGH", "code": "majority_tests_skipped", "passed": passed, "skipped": skipped})
    else:
        files = [target] if target.is_file() else [p for p in sorted(target.rglob("*")) if p.is_file() and p.suffix.lower() in {".py", ".js", ".ts"} and ("test" in p.name.lower() or "spec" in p.name.lower())][:150]
        if not files:
            findings.append({"severity": "HIGH", "code": "no_test_files_found"})
        for fp in files:
            raw = fp.read_text(encoding="utf-8", errors="replace")
            for pat, sev, code in TRAPS:
                if re.search(pat, raw):
                    findings.append({"severity": sev, "code": code, "file": str(fp)})
    verdict = "REAL_GREEN" if not findings else "PHANTOM_GREEN_RISK"
    return {
        "schema": "arc-testing-phantom-green/1",
        "skill": "testing-phantom-green-audit",
        "target": str(target),
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": make_next_step(["pr-verification-gate", "playwright-test-verifier", "eval-contamination-audit"]),
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 audit_test_suite.py <tests-dir-or-summary.json>", file=sys.stderr)
        return 2
    res = audit(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "REAL_GREEN" else 1

if __name__ == "__main__":
    raise SystemExit(main())
