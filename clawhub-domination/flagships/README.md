# Five flagship experiences
Experience layer over existing listings — not duplicate listings.
| Flagship | Listing slug | Demo proof |
|---|---|---|
| ARC Retry Guard | api-retry-idempotency | 4 attempts, 2 executions, 2 duplicates blocked |
| ARC Authority Guard | mcp-tool-permissions | 2 allow / 2 deny / 2 escalate |
| ARC Payment Guard | stripe-payment-guard | 1 allow / 3 blocked, test data |
| ARC Evidence Examiner | arc-examiner | 3 supported / 2 unsupported |
| ARC Reliability Monitor | cron-monitor-watchdog | 2 healthy / 2 failed documented |
Each folder: SKILL.md, demo.py (stdlib, no network/account), expected-output.txt, proof-output.txt (actual run), LIMITATIONS.md. Run: python3 {dir}/demo.py — result in well under a minute.
