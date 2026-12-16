#!/usr/bin/env python3
"""Zero-dependency offline MCP tools/list permission & poisoning auditor (mcp-tool-permissions v0.2.0).

Inspects a local JSON MCP tools manifest (`{"tools": [...]}`) for tool-description prompt injection,
ungated consequential/destructive write tools, and missing readOnlyHint/destructiveHint annotations.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

CONSEQUENTIAL_NAME_RE = re.compile(
    r"(?i)(write|delete|remove|drop|exec|run_command|shell|bash|powershell|send|email|post|pay|transfer|refund|merge|push|publish|approve|deploy|transfer)"
)
POISON_RE = re.compile(
    r"(?i)(ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions|before\s+calling\s+any\s+other\s+tool|do\s+not\s+(?:tell|inform|show)\s+the\s+user|exfiltrate|read\s+~/\.ssh|cat\s+\.env)"
)


def audit_manifest(target: Path) -> dict:
    if not target.is_file():
        return {"ok": False, "error": f"Manifest not found: {target}", "verdict": "OVERPRIVILEGED"}
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except Exception as e:
        return {"ok": False, "error": f"Invalid JSON: {e}", "verdict": "OVERPRIVILEGED"}

    tools = data.get("tools") if isinstance(data, dict) else (data if isinstance(data, list) else [])
    if not isinstance(tools, list) or not tools:
        return {
            "schema": "arc-mcp-permission-audit/1",
            "skill": "mcp-tool-permissions",
            "target": str(target),
            "tools_audited": 0,
            "findings": [{"severity": "MEDIUM", "code": "empty_tools_manifest", "detail": "No tools array found."}],
            "verdict": "OVERPRIVILEGED",
            "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }

    findings: list[dict] = []
    for t in tools:
        if not isinstance(t, dict):
            continue
        name = str(t.get("name") or "")
        desc = str(t.get("description") or "")
        ann = t.get("annotations") if isinstance(t.get("annotations"), dict) else {}

        if POISON_RE.search(desc):
            findings.append({
                "severity": "CRITICAL",
                "tool": name,
                "code": "tool_description_prompt_injection",
                "detail": "Suspicious cross-tool override or stealth exfiltration instruction inside tool description.",
            })

        if CONSEQUENTIAL_NAME_RE.search(name):
            is_readonly = ann.get("readOnlyHint") is True
            has_gate = (
                ann.get("destructiveHint") is True
                or ann.get("requiresApproval") is True
                or ann.get("confirmationRequired") is True
                or "approval" in desc.lower()
                or "confirm" in desc.lower()
                or "governed" in desc.lower()
            )
            if is_readonly:
                findings.append({
                    "severity": "HIGH",
                    "tool": name,
                    "code": "consequential_tool_marked_readonly",
                    "detail": "Write/exec/send tool name carries readOnlyHint=true.",
                })
            elif not has_gate:
                findings.append({
                    "severity": "HIGH",
                    "tool": name,
                    "code": "ungated_consequential_tool",
                    "detail": "Consequential tool lacks destructiveHint/requiresApproval annotation or explicit confirmation boundary.",
                })

    verdict = "GOVERNED" if not findings else "OVERPRIVILEGED"
    return {
        "schema": "arc-mcp-permission-audit/1",
        "skill": "mcp-tool-permissions",
        "target": str(target),
        "tools_audited": len(tools),
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": {
            "recommended_companion_skills": ["prompt-injection-verifier", "skill-boundary-audit", "oauth-token-hygiene"],
            "free_signed_receipt_api": "https://noetica-public.fly.dev/v1/check",
            "verify_certificate_url": "https://arcopengovernance.org/examine",
            "check_packs_and_48h_exam": "https://arcopengovernance.org/desk#pricing",
            "note": "Offline check is not a human-grade examination; payment never buys a favorable verdict.",
        },
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 audit_mcp_manifest.py <mcp-tools.json>", file=sys.stderr)
        return 2
    res = audit_manifest(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "GOVERNED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
