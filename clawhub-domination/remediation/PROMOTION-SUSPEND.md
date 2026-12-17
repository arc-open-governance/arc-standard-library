# Promotion-suspend list — do not promote until corrected republish + clean rescan + test evidence

## P0
- `skill-boundary-audit` 0.2.1 -> 0.2.2 — Emitted SAFE_TO_INSTALL without inspecting executable code; undeclared network capability.
- `pr-verification-gate` 0.2.1 -> 0.2.2 — Reported release success without verifying tests or production artifacts.
- `wallet-spend-cap` 0.2.0 -> 0.2.1 — Issued authorization from static checks without verifying transaction safeguards.
- `rag-citation-checker` 0.2.0 -> 0.2.1 — Reported GROUNDED without verifying sources, quotations, or claims.
- `agent-guardrails-audit` 0.1.0 -> 0.1.1 — Successful security verdict from configuration claims without checking enforcement; promo/unpinned installs.
- `security-boundary-scan` 0.1.0 -> 0.1.1 — Unrelated promotions and unpinned bulk installation recommendations in output.

## P1
- `mcp-tool-permissions` 0.2.0 -> 0.2.1 — Hints/wording treated as consent proof; GOVERNED without observed enforcement.
- `stripe-payment-guard` 0.2.0 -> 0.2.1 — READY implied production-safe protection beyond heuristic checks.
- `llm-cost-budget-guard` 0.2.0 -> 0.2.1 — Promised enforcement; static audit could pass without verifying safeguards/fallback.
- `cron-monitor-watchdog` 0.2.1 -> 0.2.2 — Timestamp-only health, promo links, unsafe fault testing.
- `take-a-value` 0.1.8 -> 0.1.9 — Remote lookup conflicted with offline expectation; missing referenced paths.

## P2
- `testing-phantom-green-audit` 0.1.0 -> 0.1.1 — Promo content and optional unpinned install recommendations.
- `ai-alignment-check` 0.1.0 -> 0.1.1 — Alignment verdict from self-reported fields; false assurance.
- `sql-query-safety-check` 0.1.0 -> 0.1.1 — Promo/unpinned install; severity without safeguard context.
- `agent-safety-check` 0.1.0 -> 0.1.1 — Configuration claims presented as verified safety; unpinned installs.
- `docker-security-audit` 0.1.0 -> 0.1.1 — Promotions and unpinned bulk installer in output.

Rule: no VoltAgent, launch, shelf-hero, or install-CTA promotion for any slug above while suspended. arc-examiner/secret-leak-scanner/webhook-replay-guard were clean in audit and are not on this list.
