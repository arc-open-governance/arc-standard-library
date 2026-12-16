#!/usr/bin/env python3
"""Zero-dependency offline PR & release verification gate (pr-verification-gate v0.2.0).

Inspects a local git repository and optional JSON test summary to catch dirty secret files,
uncommitted changes, skipped/zero tests, and emit a pinned arc-pr-verification-gate/1 receipt.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SECRET_FILE_RE = re.compile(r"(?i)(^|/)(\.env(\..+)?|id_ed25519|id_rsa|.*\.pem|.*\.key|secrets\.json)$")


def git_out(repo: Path, *args: str) -> tuple[int, str]:
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=15)
    return p.returncode, (p.stdout or "").strip()


def run_gate(repo: Path, tests_json: Path | None) -> dict:
    rc_sha, sha = git_out(repo, "rev-parse", "HEAD")
    rc_br, branch = git_out(repo, "rev-parse", "--abbrev-ref", "HEAD")
    rc_st, status_raw = git_out(repo, "status", "--porcelain")
    if rc_sha != 0:
        return {"ok": False, "error": f"Not a valid git repo: {repo}", "verdict": "FAIL"}

    dirty_files = [ln[3:].strip() for ln in status_raw.splitlines() if ln.strip()]
    secret_hits = [f for f in dirty_files if SECRET_FILE_RE.search(f.replace("\\", "/"))]
    rc_ls, tracked_raw = git_out(repo, "ls-files")
    tracked_secrets = [f for f in tracked_raw.splitlines() if SECRET_FILE_RE.search(f.replace("\\", "/"))]

    blockers = []
    if secret_hits or tracked_secrets:
        blockers.append({"code": "secret_file_in_repo", "files": sorted(set(secret_hits + tracked_secrets))})

    test_summary = None
    if tests_json is not None:
        if not tests_json.is_file():
            blockers.append({"code": "missing_tests_json", "path": str(tests_json)})
        else:
            tdata = json.loads(tests_json.read_text(encoding="utf-8"))
            passed = int(tdata.get("passed", 0))
            failed = int(tdata.get("failed", 0))
            skipped = int(tdata.get("skipped", 0))
            test_summary = {"passed": passed, "failed": failed, "skipped": skipped}
            if failed > 0:
                blockers.append({"code": "failing_tests", "failed": failed})
            if passed == 0:
                blockers.append({"code": "zero_tests_passed_phantom_green"})

    if blockers:
        verdict = "FAIL"
    elif dirty_files:
        verdict = "NEEDS_EVIDENCE"
    else:
        verdict = "PASS"

    return {
        "schema": "arc-pr-verification-gate/1",
        "skill": "pr-verification-gate",
        "repo": str(repo),
        "branch": branch if rc_br == 0 else "unknown",
        "commit_sha": sha,
        "dirty_files_count": len(dirty_files),
        "secret_files_detected": sorted(set(secret_hits + tracked_secrets)),
        "test_summary": test_summary,
        "blockers": blockers,
        "lifecycle_stage": "dirty_working_tree" if dirty_files else "clean_committed",
        "verdict": verdict,
        "next_step": {
            "recommended_companion_skills": ["code-review-verifier", "testing-phantom-green-audit", "secret-leak-scanner"],
            "free_signed_receipt_api": "https://noetica-public.fly.dev/v1/check",
            "verify_certificate_url": "https://arcopengovernance.org/examine",
            "check_packs_and_48h_exam": "https://arcopengovernance.org/desk#pricing",
            "note": "Offline check is not a human-grade examination; payment never buys a favorable verdict.",
        },
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 verify_pr_gate.py <repo-path> [tests-summary.json]", file=sys.stderr)
        return 2
    repo = Path(sys.argv[1])
    tjson = Path(sys.argv[2]) if len(sys.argv) >= 3 else None
    res = run_gate(repo, tjson)
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
