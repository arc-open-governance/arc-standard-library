#!/usr/bin/env python3
"""Zero-dependency offline Dockerfile hardening auditor (docker-security-audit v0.1.0)."""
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

def audit(target: Path) -> dict:
    df = target / "Dockerfile" if target.is_dir() else target
    if not df.is_file():
        return {"ok": False, "error": f"Dockerfile not found: {df}", "verdict": "HARDENING_REQUIRED"}
    raw = df.read_text(encoding="utf-8", errors="replace")
    findings = []
    if re.search(r"(?im)^FROM\s+[^\s:]+:latest\b", raw) or re.search(r"(?im)^FROM\s+[a-z0-9._/-]+\s*$", raw):
        findings.append({"severity": "MEDIUM", "code": "unpinned_latest_base_image", "detail": "Pin base image version or SHA-256 digest instead of :latest."})
    if not re.search(r"(?im)^USER\s+(?!root\b|0\b)\S+", raw):
        findings.append({"severity": "HIGH", "code": "runs_as_root", "detail": "No non-root USER instruction found."})
    if re.search(r"(?im)^(?:ENV|ARG)\s+[^\n]*(?:SECRET|PASSWORD|API_KEY|TOKEN)\s*=\s*\S+", raw):
        findings.append({"severity": "CRITICAL", "code": "secret_baked_in_dockerfile", "detail": "Secret/token value appears directly in ENV/ARG instruction."})
    if not re.search(r"(?im)^HEALTHCHECK\b", raw):
        findings.append({"severity": "LOW", "code": "missing_healthcheck", "detail": "No HEALTHCHECK declared."})
    if re.search(r"(?im)^COPY\s+\.\s+", raw) and not (df.parent / ".dockerignore").is_file():
        findings.append({"severity": "HIGH", "code": "copy_all_without_dockerignore", "detail": "COPY . used with no .dockerignore present."})
    sevs = {f["severity"] for f in findings}
    verdict = "CONTAINER_HARDENED" if not (sevs & {"CRITICAL", "HIGH", "MEDIUM"}) else "HARDENING_REQUIRED"
    return {
        "schema": "arc-docker-security-audit/1",
        "skill": "docker-security-audit",
        "target": str(df),
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": make_next_step(["docker-container-guard", "secret-leak-scanner", "terraform-plan-guard"]),
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 audit_dockerfile.py <Dockerfile-or-dir>", file=sys.stderr)
        return 2
    res = audit(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "CONTAINER_HARDENED" else 1

if __name__ == "__main__":
    raise SystemExit(main())
