#!/usr/bin/env python3
"""Zero-dependency offline SQL injection & DDL safety checker (sql-query-safety-check v0.1.0)."""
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
    (r"(?i)execute\s*\(\s*f['\"](?:SELECT|INSERT|UPDATE|DELETE|DROP)[^'\"]*\{", "CRITICAL", "python_fstring_sql_injection"),
    (r"(?i)(?:query|execute)\s*\(\s*`(?:SELECT|INSERT|UPDATE|DELETE|DROP)[^`]*\$\{", "CRITICAL", "js_template_sql_injection"),
    (r"(?i)(?:SELECT|DELETE|UPDATE)\s+[^\n]*['\"]\s*\+\s*[a-zA-Z_]", "CRITICAL", "string_concat_sql_injection"),
    (r"(?i)\b(?:DROP\s+TABLE|TRUNCATE\s+TABLE)\b", "HIGH", "destructive_ddl_present"),
]

def audit(target: Path) -> dict:
    files = [target] if target.is_file() else [p for p in sorted(target.rglob("*")) if p.is_file() and p.suffix.lower() in {".py", ".js", ".ts", ".sql"} and ".git" not in p.parts and "node_modules" not in p.parts][:150]
    findings = []
    for fp in files:
        raw = fp.read_text(encoding="utf-8", errors="replace")
        for pat, sev, code in PATTERNS:
            if re.search(pat, raw):
                findings.append({"severity": sev, "code": code, "file": str(fp)})
    verdict = "SQL_SAFE" if not findings else "SQL_INJECTION_OR_DDL_RISK"
    return {
        "schema": "arc-sql-query-safety/1",
        "skill": "sql-query-safety-check",
        "target": str(target),
        "files_scanned": len(files),
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": make_next_step(["sql-injection-audit", "database-migration-guard", "mcp-tool-permissions"]),
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 check_sql_safety.py <file-or-dir>", file=sys.stderr)
        return 2
    res = audit(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "SQL_SAFE" else 1

if __name__ == "__main__":
    raise SystemExit(main())
