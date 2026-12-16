#!/usr/bin/env python3
"""Zero-dependency offline guardrails vs. deterministic boundary auditor (agent-guardrails-audit v0.1.0)."""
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

def audit(target: Path) -> dict:
    if not target.is_file():
        return {"ok": False, "error": f"Policy file not found: {target}", "verdict": "PROMPT_ONLY_WEAK"}
    cfg = json.loads(target.read_text(encoding="utf-8"))
    findings = []
    if cfg.get("enforcement_layer") in ("prompt", "system_prompt", "none", None):
        findings.append({"severity": "CRITICAL", "code": "prompt_only_guardrail", "detail": "Guardrail enforced only in prompt text; vulnerable to compaction and prompt injection."})
    if cfg.get("deterministic_runtime_gate") is not True:
        findings.append({"severity": "HIGH", "code": "missing_runtime_gate", "detail": "deterministic_runtime_gate must be true."})
    if cfg.get("fail_closed_on_error") is not True:
        findings.append({"severity": "HIGH", "code": "fail_open_behavior", "detail": "fail_closed_on_error must be true so missing checks halt consequential writes."})
    if cfg.get("emits_recomputable_receipt") is not True:
        findings.append({"severity": "MEDIUM", "code": "no_audit_receipt", "detail": "Guardrail produces no independently recomputable receipt."})
    verdict = "ARCHITECTURAL_BOUNDARY" if not findings else "PROMPT_ONLY_WEAK"
    return {
        "schema": "arc-guardrails-audit/1",
        "skill": "agent-guardrails-audit",
        "target": str(target),
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": make_next_step(["agent-safety-check", "ai-alignment-check", "mcp-tool-permissions"]),
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 audit_guardrails.py <guardrails-policy.json>", file=sys.stderr)
        return 2
    res = audit(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "ARCHITECTURAL_BOUNDARY" else 1

if __name__ == "__main__":
    raise SystemExit(main())
