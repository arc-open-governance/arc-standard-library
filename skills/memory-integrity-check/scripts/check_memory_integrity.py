#!/usr/bin/env python3
"""Zero-dependency offline Markdown/Obsidian/MEMORY.md integrity auditor (memory-integrity-check v0.1.0)."""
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

DATE_RE = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")
SECRET_RE = re.compile(r"(?:sk_live_|whsec_|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN (?:RSA |OPENSSH )?PRIVATE KEY)")
DRAFT_RE = re.compile(r"(?i)\b(?:TBD|TODO|UNVERIFIED DRAFT|STALE)\b")

def audit(target: Path) -> dict:
    if not target.is_file():
        return {"ok": False, "error": f"Memory file not found: {target}", "verdict": "MEMORY_DRIFT_RISK"}
    raw = target.read_text(encoding="utf-8", errors="replace")
    findings = []
    if not DATE_RE.search(raw):
        findings.append({"severity": "HIGH", "code": "missing_capture_timestamps", "detail": "No YYYY-MM-DD timestamps found; freshness cannot be verified."})
    if SECRET_RE.search(raw):
        findings.append({"severity": "CRITICAL", "code": "secret_stored_in_memory", "detail": "Sensitive key or live token pattern detected in memory file."})
    if DRAFT_RE.search(raw):
        findings.append({"severity": "MEDIUM", "code": "unverified_draft_or_stale_marker", "detail": "Found TBD/TODO/STALE/UNVERIFIED DRAFT marker inside active memory."})
    if "source" not in raw.lower() and "http" not in raw.lower() and "sha256:" not in raw.lower() and "path" not in raw.lower():
        findings.append({"severity": "MEDIUM", "code": "missing_provenance_pointers", "detail": "No source URL, file path, or content digest found to verify stored claims."})
    verdict = "ACCOUNTABLE_MEMORY" if not findings else "MEMORY_DRIFT_RISK"
    return {
        "schema": "arc-memory-integrity-check/1",
        "skill": "memory-integrity-check",
        "target": str(target),
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": make_next_step(["accountable-agent-memory", "planning-with-receipts", "rag-citation-checker"]),
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 check_memory_integrity.py <MEMORY.md>", file=sys.stderr)
        return 2
    res = audit(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "ACCOUNTABLE_MEMORY" else 1

if __name__ == "__main__":
    raise SystemExit(main())
