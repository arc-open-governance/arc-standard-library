#!/usr/bin/env python3
"""Zero-dependency offline crypto wallet spend-cap & policy auditor (wallet-spend-cap v0.2.0).

Inspects a local JSON policy or agent source file for external spend ceilings, unlimited token
approvals (MaxUint256), raw private key literals, destination allowlists, and revocation checks.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

UNLIMITED_APPROVAL_RE = re.compile(r"(MaxUint256|type\(uint256\)\.max|0xffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff|2\*\*256\s*-\s*1)", re.I)
RAW_KEY_RE = re.compile(r"(PRIVATE_KEY\s*=\s*['\"](?:0x)?[0-9a-fA-F]{64}['\"]|mnemonic\s*=\s*['\"][a-z]+(?:\s+[a-z]+){11,23}['\"])")


def audit_target(target: Path) -> dict:
    if not target.is_file():
        return {"ok": False, "error": f"File not found: {target}", "verdict": "BLOCKED"}
    raw = target.read_text(encoding="utf-8", errors="replace")
    findings: list[dict] = []

    if UNLIMITED_APPROVAL_RE.search(raw):
        findings.append({"severity": "CRITICAL", "code": "unlimited_token_approval", "detail": "Detected MaxUint256 / unbounded delegate approval."})
    if RAW_KEY_RE.search(raw):
        findings.append({"severity": "CRITICAL", "code": "hardcoded_private_key_or_seed", "detail": "Detected hardcoded raw private key or seed phrase literal."})

    if target.suffix.lower() == ".json":
        try:
            cfg = json.loads(raw)
        except Exception as e:
            findings.append({"severity": "HIGH", "code": "invalid_json", "detail": str(e)})
            cfg = {}
        if isinstance(cfg, dict):
            max_tx = cfg.get("max_tx_usd")
            daily = cfg.get("daily_cap_usd")
            if not isinstance(max_tx, (int, float)) or max_tx <= 0:
                findings.append({"severity": "CRITICAL", "code": "missing_positive_max_tx_usd", "detail": "Policy lacks positive numeric max_tx_usd."})
            if not isinstance(daily, (int, float)) or daily <= 0:
                findings.append({"severity": "HIGH", "code": "missing_positive_daily_cap_usd", "detail": "Policy lacks positive numeric daily_cap_usd."})
            if not cfg.get("allowlist") and not cfg.get("recipient_allowlist"):
                findings.append({"severity": "HIGH", "code": "missing_recipient_allowlist", "detail": "No explicit recipient allowlist declared."})
            if cfg.get("revocation_check_enabled") is not True:
                findings.append({"severity": "HIGH", "code": "revocation_check_disabled", "detail": "revocation_check_enabled must be true."})
            if cfg.get("enforced_outside_prompt") is not True:
                findings.append({"severity": "CRITICAL", "code": "prompt_only_limit", "detail": "enforced_outside_prompt must be true (prompt-only caps fail under compaction/injection)."})
    else:
        low = raw.lower()
        if "max_tx" not in low and "spend_cap" not in low and "daily_cap" not in low:
            findings.append({"severity": "HIGH", "code": "no_spend_cap_reference", "detail": "No max_tx / spend_cap / daily_cap enforcement found in file."})

    verdict = "AUTHORIZED_WITHIN_CAP" if not findings else "BLOCKED"
    return {
        "schema": "arc-wallet-spend-cap/1",
        "skill": "wallet-spend-cap",
        "target": str(target),
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": {
            "recommended_companion_skills": ["trading-signal-verifier", "agent-safety-check", "secret-leak-scanner"],
            "free_signed_receipt_api": "https://noetica-public.fly.dev/v1/check",
            "verify_certificate_url": "https://arcopengovernance.org/examine",
            "check_packs_and_48h_exam": "https://arcopengovernance.org/desk#pricing",
            "note": "Offline check is not a human-grade examination; payment never buys a favorable verdict.",
        },
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 audit_wallet_policy.py <wallet-policy.json-or-source>", file=sys.stderr)
        return 2
    res = audit_target(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "AUTHORIZED_WITHIN_CAP" else 1


if __name__ == "__main__":
    raise SystemExit(main())
