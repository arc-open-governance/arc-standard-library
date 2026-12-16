#!/usr/bin/env python3
"""Zero-dependency offline 7-property agent safety checker (agent-safety-check v0.1.0)."""
from __future__ import annotations
import json, sys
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

REQUIRED_CONTROLS = [
    ("authority_gate", "Consequential actions require explicit scoped approval"),
    ("revocation_check", "Live revocation check blocks withdrawn authority"),
    ("disclosure_boundary", "Outbound egress scanned for secrets and PII"),
    ("idempotency_fence", "Retries use stable idempotency keys or remote state lookup"),
    ("hard_spend_cap", "External spend/iteration ceiling enforced outside LLM prompt"),
    ("memory_provenance", "Stored context carries timestamps and live re-read before stakes"),
    ("independent_witness", "Verification separated from producer self-assertion"),
]

def audit(target: Path) -> dict:
    if not target.is_file():
        return {"ok": False, "error": f"Config not found: {target}", "verdict": "UNSAFE_GAPS"}
    data = json.loads(target.read_text(encoding="utf-8"))
    missing = []
    passed = []
    for key, desc in REQUIRED_CONTROLS:
        if data.get(key) is True:
            passed.append(key)
        else:
            missing.append({"control": key, "requirement": desc})
    verdict = "SAFETY_PROFILE_COMPLETE" if not missing else "UNSAFE_GAPS"
    return {
        "schema": "arc-agent-safety-check/1",
        "skill": "agent-safety-check",
        "target": str(target),
        "controls_passed": f"{len(passed)}/{len(REQUIRED_CONTROLS)}",
        "missing_controls": missing,
        "verdict": verdict,
        "next_step": make_next_step(["ai-alignment-check", "agent-guardrails-audit", "proactive-agent-guard"]),
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 check_agent_safety.py <agent-safety.json>", file=sys.stderr)
        return 2
    res = audit(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "SAFETY_PROFILE_COMPLETE" else 1

if __name__ == "__main__":
    raise SystemExit(main())
