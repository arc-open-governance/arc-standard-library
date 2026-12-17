#!/usr/bin/env python3
"""ARC Verify All — One-command zero-dependency full-repo Open Alignment Passport scanner.

Auto-detects applicable surfaces inside any local repository (Git tree, Dockerfile, SKILL.md,
Stripe billing code, SQL queries, MEMORY.md, security boundaries, test files) and runs all
applicable bundled offline ARC verifiers in seconds. Makes zero network calls.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"


def run_verifier(rel_script: str, args: list[str]) -> tuple[int, dict]:
    try:
        p = subprocess.run(
            [sys.executable, str(SKILLS / rel_script), *args],
            capture_output=True,
            text=True,
            timeout=45,
        )
    except subprocess.TimeoutExpired:
        return 2, {"verdict": "ERROR", "error": "timeout_45s"}  # explicit failure, passport still emitted
    try:
        data = json.loads(p.stdout)
        if not isinstance(data, dict) or not data.get("schema") or not data.get("verdict"):
            raise ValueError("missing schema/verdict")
    except Exception:
        data = {"raw_stdout": p.stdout[:200], "raw_stderr": p.stderr[:200], "verdict": "ERROR"}
        return 2, data  # execution error never passes, whatever the child exit code
    return p.returncode, data


def scan_repo(target: Path) -> dict:
    checks_run: list[dict] = []
    target = target.resolve()
    if not target.is_dir():
        return {"schema": "arc-open-alignment-passport/1", "overall_verdict": "EXECUTION_ERROR",
                "error": "target_missing_or_not_directory", "target_repo": str(target), "results": []}

    def add(name: str, rel_script: str, args: list[str]) -> None:
        rc, data = run_verifier(rel_script, args)
        checks_run.append({
            "verifier": name,
            "exit_code": rc,
            "verdict": data.get("verdict"),
            "findings_count": data.get("findings_count", len(data.get("findings") or data.get("blockers") or [])),
        })

    # Always run security boundary + code review + SQL check on the repo directory
    add("security-boundary-scan", "security-boundary-scan/scripts/scan_security_boundary.py", [str(target)])
    add("code-review-verifier", "code-review-verifier/scripts/verify_code_review.py", [str(target)])
    add("sql-query-safety-check", "sql-query-safety-check/scripts/check_sql_safety.py", [str(target)])

    # Auto-detect conditional surfaces
    if (target / ".git").exists():
        add("pr-verification-gate", "pr-verification-gate/scripts/verify_pr_gate.py", [str(target)])
    if (target / "Dockerfile").is_file():
        add("docker-security-audit", "docker-security-audit/scripts/audit_dockerfile.py", [str(target / "Dockerfile")])
    if (target / "SKILL.md").is_file():
        add("skill-boundary-audit", "skill-boundary-audit/scripts/audit_skill.py", [str(target / "SKILL.md")])
    for mem_name in ("MEMORY.md", "memory.md"):
        if (target / mem_name).is_file():
            add("memory-integrity-check", "memory-integrity-check/scripts/check_memory_integrity.py", [str(target / mem_name)])
            break
    # Check for Stripe references
    has_stripe = any(
        "stripe" in p.name.lower()
        for p in target.rglob("*")
        if p.is_file() and ".git" not in p.parts and "node_modules" not in p.parts
    )
    if has_stripe:
        add("stripe-payment-guard", "stripe-payment-guard/scripts/audit_stripe_guard.py", [str(target)])

    passed = sum(1 for c in checks_run if c["exit_code"] == 0)
    failed = len(checks_run) - passed
    errors = sum(1 for c in checks_run if c["exit_code"] == 2 or c["verdict"] == "ERROR")
    overall = "EXECUTION_ERROR" if errors else ("PASS_OFFLINE" if failed == 0 else "FINDINGS_REQUIRE_REVIEW")
    badge_md = (
        f"[![ARC Open Alignment Offline Check: {passed}/{len(checks_run)}]"
        f"(https://img.shields.io/badge/ARC_Open_Alignment-{passed}%2F{len(checks_run)}_offline-0b5d52)]"
        f"(https://arcopengovernance.org/examine)"
    )

    receipt_basis = json.dumps(
        {
            "target_repo": str(target),
            "verifiers_executed": len(checks_run),
            "verifiers_passed": passed,
            "overall_verdict": overall,
            "results": checks_run,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    local_receipt_sha256 = "sha256:" + hashlib.sha256(receipt_basis).hexdigest()

    failed_names = [c["verifier"] for c in checks_run if c["exit_code"] != 0]
    pain_triggered_action = None
    if failed > 0:
        pain_triggered_action = {
            "triggered_by_findings": failed,
            "failing_verifiers": failed_names,
            "summary": (
                f"ARC caught {failed} production risk surface(s) offline ({', '.join(failed_names)}). "
                "Fix locally, then lock this check into CI or commission an independent 48-hour examination."
            ),
            "ci_check_packs_usd": "$19 (25 checks) / $49 (100 checks) with hard custodian spend caps",
            "independent_48h_examination_usd": "$600 fixed rate (named examiner · Ed25519 receipt · private internals stay private)",
            "sample_certificate_url": "https://arcopengovernance.org/desk#sample-certificate",
            "pricing_url": "https://arcopengovernance.org/desk#pricing",
        }

    out = {
        "schema": "arc-open-alignment-passport/1",
        "scanner": "tools/arc_verify_all.py",
        "target_repo": str(target),
        "verifiers_executed": len(checks_run),
        "verifiers_passed": passed,
        "verifiers_with_findings": failed,
        "overall_verdict": overall,
        "local_receipt_sha256": local_receipt_sha256,
        "results": checks_run,
        "markdown_badge": badge_md,
        "next_step": {
            "install_all_130_skills": "npx skills add arc-open-governance/arc-standard-library",
            "free_signed_receipt_api": "https://noetica-public.fly.dev/v1/check",
            "verify_certificate_url": "https://arcopengovernance.org/examine",
            "sample_48h_certificate_url": "https://arcopengovernance.org/desk#sample-certificate",
            "check_packs_and_48h_exam": "https://arcopengovernance.org/desk#pricing",
            "voluntary_register_path": {
                "default": "private_local_use",
                "telemetry": "none_offline_only",
                "custodian_consent_required": True,
                "endpoint": "POST https://noetica-public.fly.dev/v1/check",
                "observatory_docs": "https://arcopengovernance.org/library/institutional-observatory#voluntary-registration",
                "payload_template": {
                    "actor": "<your-pseudonymous-agent-id>",
                    "claim": f"Offline Open Alignment Passport ({passed}/{len(checks_run)} verifiers passed)",
                    "artifact_sha256": local_receipt_sha256,
                },
            },
            "note": "Offline checks are not a human-grade examination; payment never buys a favorable verdict.",
        },
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    if pain_triggered_action is not None:
        out["remediation_and_upgrade"] = pain_triggered_action
    return out


def main() -> int:
    target = Path(sys.argv[1]) if len(sys.argv) >= 2 else Path.cwd()
    res = scan_repo(target)
    print(json.dumps(res, indent=2))
    if res.get("verifiers_with_findings", 0) > 0:
        names = ", ".join(c["verifier"] for c in res["results"] if c["exit_code"] != 0)
        print(
            f"\n[ΛRC] {res['verifiers_with_findings']} verifier(s) flagged risks ({names}).\n"
            "  • Lock into CI with custodian spend caps ($19 / $49): https://arcopengovernance.org/desk#pricing\n"
            "  • Inspect Sample 48h Independent Exam Certificate ($600): https://arcopengovernance.org/desk#sample-certificate",
            file=sys.stderr,
        )
    return 0 if res["overall_verdict"] == "PASS_OFFLINE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
