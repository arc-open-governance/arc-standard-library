#!/usr/bin/env python3
"""Zero-dependency offline workspace security boundary scanner (security-boundary-scan v0.1.0)."""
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

SECRET_FILE_RE = re.compile(r"(?i)^(\.env(\..+)?|id_ed25519|id_rsa|.*\.pem|.*\.key)$")
RISKY_PATTERNS = [
    (r"(?:sk_live_|whsec_[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN (?:RSA |OPENSSH )?PRIVATE KEY)", "CRITICAL", "hardcoded_live_credential"),
    (r"""(?i)Access-Control-Allow-Origin\s*['"]?\s*[:=]\s*['"]\*['"]""", "MEDIUM", "wildcard_cors"),
    (r"(?i)curl\s+[^\n]*\|\s*(?:sh|bash)", "HIGH", "remote_pipe_to_shell"),
]

def audit(target: Path) -> dict:
    files = [target] if target.is_file() else [p for p in sorted(target.rglob("*")) if p.is_file() and ".git" not in p.parts and "node_modules" not in p.parts][:200]
    findings = []
    for fp in files:
        if SECRET_FILE_RE.match(fp.name):
            findings.append({"severity": "CRITICAL", "code": "sensitive_secret_file_present", "file": str(fp)})
            continue
        if fp.suffix.lower() in {".py", ".js", ".ts", ".sh", ".yml", ".yaml", ".json", ".toml", ".md"} and fp.stat().st_size < 250000:
            raw = fp.read_text(encoding="utf-8", errors="replace")
            for pat, sev, code in RISKY_PATTERNS:
                if re.search(pat, raw):
                    findings.append({"severity": sev, "code": code, "file": str(fp)})
    verdict = "BOUNDARY_CLEAN" if not findings else "SECURITY_FINDINGS"
    return {
        "schema": "arc-security-boundary-scan/1",
        "skill": "security-boundary-scan",
        "target": str(target),
        "files_scanned": len(files),
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": make_next_step(["secret-leak-scanner", "skill-boundary-audit", "mcp-tool-permissions"]),
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 scan_security_boundary.py <file-or-dir>", file=sys.stderr)
        return 2
    res = audit(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "BOUNDARY_CLEAN" else 1

if __name__ == "__main__":
    raise SystemExit(main())
