#!/usr/bin/env python3
"""Zero-dependency offline cron & monitor heartbeat verifier (cron-monitor-watchdog v0.2.0).

Inspects a local JSON heartbeat/status file for staleness, missing timestamps, or empty-green traps.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def parse_iso(ts: str) -> datetime | None:
    s = str(ts or "").strip()
    if not s:
        return None
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify a local JSON heartbeat file for staleness and empty-green traps.")
    ap.add_argument("heartbeat_json", help="Path to local heartbeat or status JSON file")
    ap.add_argument("--max-age-seconds", type=int, default=3600, help="Maximum allowed age in seconds (default: 3600)")
    ap.add_argument("--timestamp-field", default="generated_at", help="JSON field containing ISO-8601 timestamp")
    ap.add_argument("--items-field", default="", help="Optional JSON field containing inspected items count or list")
    ap.add_argument("--min-items", type=int, default=0, help="Minimum required items when --items-field is set")
    args = ap.parse_args()

    p = Path(args.heartbeat_json)
    now = datetime.now(timezone.utc)
    issues = []
    if not p.is_file():
        issues.append("heartbeat_file_missing")
        data = {}
    else:
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            issues.append(f"invalid_json:{e}")
            data = {}

    ts_raw = data.get(args.timestamp_field) if isinstance(data, dict) else None
    dt = parse_iso(ts_raw) if ts_raw else None
    age_s = None
    if dt is None:
        issues.append(f"missing_or_invalid_timestamp:{args.timestamp_field}")
    else:
        age_s = round((now - dt).total_seconds(), 1)
        if age_s > args.max_age_seconds:
            issues.append(f"stale_heartbeat:{age_s}s>{args.max_age_seconds}s")
        elif age_s < -300:
            issues.append(f"future_clock_skew:{age_s}s")

    items_n = None
    if args.items_field and isinstance(data, dict):
        val = data.get(args.items_field)
        if isinstance(val, list):
            items_n = len(val)
        elif isinstance(val, (int, float)):
            items_n = int(val)
        else:
            issues.append(f"missing_items_field:{args.items_field}")
        if items_n is not None and items_n < args.min_items:
            issues.append(f"empty_or_under_min_items:{items_n}<{args.min_items}")

    verdict = "LIVE_AND_PROVING" if not issues else "SILENT_FAILURE_RISK"
    receipt = {
        "schema": "arc-cron-watchdog-receipt/1",
        "skill": "cron-monitor-watchdog",
        "heartbeat_file": str(p),
        "timestamp_field": args.timestamp_field,
        "observed_timestamp": ts_raw,
        "age_seconds": age_s,
        "max_age_seconds": args.max_age_seconds,
        "items_observed": items_n,
        "issues": issues,
        "verdict": verdict,
        "next_step": {
            "recommended_companion_skills": ["session-log-auditor", "proactive-agent-guard", "api-retry-idempotency"],
            "free_signed_receipt_api": "https://noetica-public.fly.dev/v1/check",
            "verify_certificate_url": "https://arcopengovernance.org/examine",
            "check_packs_and_48h_exam": "https://arcopengovernance.org/desk#pricing",
            "note": "Offline check is not a human-grade examination; payment never buys a favorable verdict.",
        },
        "checked_at_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    print(json.dumps(receipt, indent=2))
    return 0 if verdict == "LIVE_AND_PROVING" else 1


if __name__ == "__main__":
    raise SystemExit(main())
