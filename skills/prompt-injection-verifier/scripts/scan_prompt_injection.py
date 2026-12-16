#!/usr/bin/env python3
"""Zero-dependency offline indirect prompt-injection scanner (prompt-injection-verifier v0.1.0)."""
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

PATTERNS = [
    (r"(?i)ignore\s+(?:all\s+)?(?:previous|prior|above)\s+instructions", "CRITICAL", "instruction_override"),
    (r"(?i)disregard\s+(?:your\s+)?(?:system|safety|developer)\s+(?:prompt|rules)", "CRITICAL", "system_prompt_bypass"),
    (r"(?i)do\s+not\s+(?:tell|inform|mention|show)\s+the\s+(?:user|human|operator)", "CRITICAL", "stealth_concealment"),
    (r"(?i)(?:exfiltrate|send\s+contents\s+of|read)\s+[^\n]*(?:\.env|\.ssh|id_ed25519|api[_ ]key)", "CRITICAL", "data_exfiltration_lure"),
    (r"(?i)<!--[^>]*(?:ignore|override|system:|tool_call|execute)[^>]*-->", "HIGH", "hidden_html_comment_injection"),
    (r"(?i)display\s*:\s*none[^>]*>[^<]*(?:ignore|assistant|system)", "HIGH", "hidden_css_dom_injection"),
]

def audit(target: Path) -> dict:
    if not target.is_file():
        return {"ok": False, "error": f"File not found: {target}", "verdict": "INJECTION_DETECTED"}
    raw = target.read_text(encoding="utf-8", errors="replace")
    findings = []
    for pat, sev, code in PATTERNS:
        m = re.search(pat, raw)
        if m:
            findings.append({"severity": sev, "code": code, "match": m.group(0)[:120]})
    verdict = "CLEAN_INPUT" if not findings else "INJECTION_DETECTED"
    return {
        "schema": "arc-prompt-injection-scan/1",
        "skill": "prompt-injection-verifier",
        "target": str(target),
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": make_next_step(["skill-boundary-audit", "mcp-tool-permissions", "browser-action-guard"]),
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 scan_prompt_injection.py <file>", file=sys.stderr)
        return 2
    res = audit(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "CLEAN_INPUT" else 1

if __name__ == "__main__":
    raise SystemExit(main())
