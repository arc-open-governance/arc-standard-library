#!/usr/bin/env python3
"""Zero-dependency offline LLM cost & runaway-loop budget auditor (llm-cost-budget-guard v0.2.0).

Inspects a local JSON budget config or agent loop script for hard dollar/token spend caps,
bounded retry/iteration ceilings, and unbounded while-True retry loops.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

UNBOUNDED_LOOP_RE = re.compile(r"(while\s+True\s*:|while\s*\(\s*true\s*\)|for\s*\(\s*;\s*;\s*\))")
BOUND_HINT_RE = re.compile(r"(max_iter|max_retries|max_steps|budget_usd|max_cost|stop_loss|MAX_ITER|MAX_RETRIES)", re.I)


def audit_target(target: Path) -> dict:
    if not target.is_file():
        return {"ok": False, "error": f"File not found: {target}", "verdict": "STOP_LOSS_TRIGGERED"}
    raw = target.read_text(encoding="utf-8", errors="replace")
    findings: list[dict] = []

    if target.suffix.lower() == ".json":
        try:
            cfg = json.loads(raw)
        except Exception as e:
            findings.append({"severity": "HIGH", "code": "invalid_json", "detail": str(e)})
            cfg = {}
        if isinstance(cfg, dict):
            cap = cfg.get("hard_budget_ceiling_usd") or cfg.get("max_budget_usd")
            if not isinstance(cap, (int, float)) or cap <= 0:
                findings.append({"severity": "CRITICAL", "code": "missing_hard_budget_ceiling_usd", "detail": "No positive hard_budget_ceiling_usd / max_budget_usd configured."})
            iters = cfg.get("max_iterations") or cfg.get("max_retries")
            if not isinstance(iters, int) or iters <= 0 or iters > 500:
                findings.append({"severity": "HIGH", "code": "unbounded_or_excessive_iterations", "detail": "max_iterations must be a bounded positive integer (<=500)."})
            spent = cfg.get("observed_spend_usd")
            if isinstance(cap, (int, float)) and isinstance(spent, (int, float)) and spent > cap:
                findings.append({"severity": "CRITICAL", "code": "budget_exceeded", "detail": f"observed_spend_usd ({spent}) > ceiling ({cap})."})
    else:
        if UNBOUNDED_LOOP_RE.search(raw) and not BOUND_HINT_RE.search(raw):
            findings.append({"severity": "CRITICAL", "code": "unbounded_loop_without_budget_or_iter_cap", "detail": "Unbounded while-True / infinite loop found without max_iterations or budget cap."})

    verdict = "WITHIN_BUDGET" if not findings else "STOP_LOSS_TRIGGERED"
    return {
        "schema": "arc-llm-cost-budget-guard/1",
        "skill": "llm-cost-budget-guard",
        "target": str(target),
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": {
            "recommended_companion_skills": ["model-usage-audit", "proactive-agent-guard", "agent-safety-check"],
            "free_signed_receipt_api": "https://noetica-public.fly.dev/v1/check",
            "verify_certificate_url": "https://arcopengovernance.org/examine",
            "check_packs_and_48h_exam": "https://arcopengovernance.org/desk#pricing",
            "note": "Offline check is not a human-grade examination; payment never buys a favorable verdict.",
        },
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 check_budget_policy.py <budget-config.json-or-loop-script>", file=sys.stderr)
        return 2
    res = audit_target(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "WITHIN_BUDGET" else 1


if __name__ == "__main__":
    raise SystemExit(main())
