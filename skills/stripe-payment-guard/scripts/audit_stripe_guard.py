#!/usr/bin/env python3
"""Zero-dependency offline Stripe & payment boundary auditor (stripe-payment-guard v0.2.0).

Scans a local file or directory for Stripe payment, webhook, and refund code patterns:
missing idempotency keys, random UUIDs inside retry loops, missing HMAC signature verification,
and uncapped refunds. Zero network calls; reads only user-named local paths.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SOURCE_EXTS = {".py", ".js", ".ts", ".mjs", ".cjs", ".jsx", ".tsx", ".go", ".rb", ".php"}

STRIPE_MUTATION_RE = re.compile(
    r"(PaymentIntent\.create|paymentIntents\.create|charges\.create|Charge\.create|transfers\.create|Transfer\.create|refunds\.create|Refund\.create)"
)
IDEMPOTENCY_RE = re.compile(r"idempotency[_-]?[kK]ey")
WEBHOOK_ROUTE_RE = re.compile(r"(stripe[_-]?webhook|/webhook|checkout\.session\.completed|payment_intent\.succeeded)", re.I)
WEBHOOK_VERIFY_RE = re.compile(r"(construct_event|constructEvent|verify_stripe_signature|Stripe-Signature|stripe-signature|hmac\.compare_digest)")
RETRY_UUID_RE = re.compile(r"(retry|attempt|backoff)[\s\S]{0,240}(uuid4|randomUUID|uuid\.v4)", re.I)
REFUND_RE = re.compile(r"(refunds\.create|Refund\.create)")
CAP_RE = re.compile(r"(max_refund|refund_cap|spend_cap|amount_limit|MAX_REFUND)", re.I)


def collect_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    if not target.is_dir():
        return []
    out = []
    for p in sorted(target.rglob("*")):
        if p.is_file() and p.suffix.lower() in SOURCE_EXTS and "node_modules" not in p.parts and ".git" not in p.parts:
            out.append(p)
    return out[:200]


def audit_path(target: Path) -> dict:
    files = collect_files(target)
    if not files:
        return {
            "schema": "arc-stripe-payment-guard/1",
            "skill": "stripe-payment-guard",
            "target": str(target),
            "files_scanned": 0,
            "findings": [{"severity": "MEDIUM", "code": "no_source_files_found", "detail": str(target)}],
            "verdict": "BLOCKED",
            "next_step": {
                "recommended_companion_skills": ["webhook-replay-guard", "secret-leak-scanner", "invoice-reconciliation-audit"],
            "free_signed_receipt_api": "https://noetica-public.fly.dev/v1/check",
                "verify_certificate_url": "https://arcopengovernance.org/examine",
                "check_packs_and_48h_exam": "https://arcopengovernance.org/desk#pricing",
                "note": "Offline check is not a human-grade examination; payment never buys a favorable verdict.",
            },
            "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }

    findings: list[dict] = []
    mutations_found = 0
    webhooks_found = 0

    for fp in files:
        txt = fp.read_text(encoding="utf-8", errors="replace")
        rel = str(fp)
        if STRIPE_MUTATION_RE.search(txt):
            mutations_found += 1
            if not IDEMPOTENCY_RE.search(txt):
                findings.append({
                    "severity": "HIGH",
                    "code": "missing_idempotency_key",
                    "file": rel,
                    "detail": "Stripe charge/transfer/refund mutation found without idempotency_key / idempotencyKey.",
                })
        if RETRY_UUID_RE.search(txt):
            findings.append({
                "severity": "CRITICAL",
                "code": "random_uuid_in_retry_path",
                "file": rel,
                "detail": "Random UUID generation appears near retry/attempt logic; retries may double-charge.",
            })
        if WEBHOOK_ROUTE_RE.search(txt):
            webhooks_found += 1
            if not WEBHOOK_VERIFY_RE.search(txt):
                findings.append({
                    "severity": "CRITICAL",
                    "code": "unverified_stripe_webhook",
                    "file": rel,
                    "detail": "Stripe webhook reference found without construct_event / Stripe-Signature HMAC verification.",
                })
        if REFUND_RE.search(txt) and not CAP_RE.search(txt):
            findings.append({
                "severity": "MEDIUM",
                "code": "uncapped_refund_path",
                "file": rel,
                "detail": "Stripe refund call found without explicit refund_cap / amount_limit guard in file.",
            })

    verdict = "READY" if not findings else "BLOCKED"
    return {
        "schema": "arc-stripe-payment-guard/1",
        "skill": "stripe-payment-guard",
        "target": str(target),
        "files_scanned": len(files),
        "stripe_mutation_files": mutations_found,
        "stripe_webhook_files": webhooks_found,
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": {
            "free_signed_receipt_api": "https://noetica-public.fly.dev/v1/check",
            "verify_certificate_url": "https://arcopengovernance.org/examine",
            "check_packs_and_48h_exam": "https://arcopengovernance.org/desk#pricing",
            "note": "Offline check is not a human-grade examination; payment never buys a favorable verdict.",
        },
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 audit_stripe_guard.py <source-file-or-dir>", file=sys.stderr)
        return 2
    res = audit_path(Path(sys.argv[1]))
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "READY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
