# ClawHub Domination — publish-ready packages (Seat 2, 2026-12-16)
35 unique SKILL.md folders in `skills/{slug}/` = 8 heroes + Group A 28,
with skill-safety-checker counted once (Hero 1 = Group A #1).
29 new, 6 retitle/republish (arc-examiner, rag-citation-checker,
secret-leak-scanner, cron-monitor-watchdog, webhook-replay-guard,
stripe-payment-guard). Tier Listed for all — evidence only.
No invented case_refs/value_ids. Rebuild: `python3 build_packages.py`.

## Publisher (Seat 1) pre-flight — do not skip
1. Validate manifest categories/topics against live ClawHub taxonomy;
   never publish landing in `other`.
2. ClawScan/audit Pass/Clean per hero before promotion.
3. Insert real case_refs/value_ids only if in hand; otherwise omit.
4. Publish wave 1 inside one 7-day trending window (heroes first,
   siblings staggered days 2-4), via the publisher CLI
   (`clawhub skill publish` per official docs; confirm flags in
   `clawhub skill publish --help` at publish time — Seat 2 did not
   invent flag syntax). Retitles republish same slug, never rename.
5. KPI: marginal install rate + 7-day hero installs, never downloads.
NOT published by Seat 2 (no publisher token this seat).

## Rank ledger + per-slug telemetry (Lane 2, live 2026-12-17T02:39Z)
`python3 rank-ledger.py` — 31 queries (3 rings) top-20, trending snapshot,
88 buyer slugs + 2 planned heroes per-slug. Outputs in `data/`:
rank-ledger-latest.json, timestamped snapshot, history JSONL,
READING-latest.md. Cron-ready, exit 0/2. Unknown=null never zero.
First reading: 29 ARC top-5 slots, ARC in top-20 on 27/31 queries,
trending ARC ranks [] — see data/READING-latest.md.
