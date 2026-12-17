# Wave-2 queue — ClawHub optimization, updated 2026-12-17 (500-search integration)

Origin: arc-standard-library PR #30 (merged 2026-12-17). 190 listings needed positioning work; 63 highest-priority improvements shipped in the patch; the remainder is this wave-2 queue, not silently dropped. This file makes the queue explicit and adds the 500-search examination priorities (Ricky report 2026-12-17; integration: SEARCH-500-INTEGRATION-2026-12-17.md in Seat-2 workspace clawhub-domination/).

Frame: 500 searches examined; ARC first 63, top five 82, present 87, competitors present/ARC absent 134, no results 279. Returning searches 221; ARC present 39.4% of returning, first 28.5%. Sampled rankings, not traffic. Strategy is presence-first: contested absence (134) is the addressable gap; empty queries (279) require territory-vs-dead triage before quota spend.

Rules: retitle/tag/extend nearest existing listing before any new listing (cap discipline); substantive capability first, buyer vocabulary second; live probe before and readback after; publication not claimed until live readback. Publisher login: Gemini. Verification: Seat 2. No emojis.

## Priority additions from 500-search examination (2026-12-17)

### Agent security — acquisition
1. skill scanner — existing gap #2 (leader skill-scanner). Extend skill-safety-checker (P1).
2. skill vetting — existing gap #3 (leader skill-vetter). Extend skill-safety-checker (P1).
3. OpenClaw skill audit — NEW. Platform-named buyer phrasing; probe live, extend skill-safety-checker or nearest audit listing; separate entry so generic terms are not assumed to cover it.
4. agent security — existing gap #1 (leader skill-vetter). Extend skill-safety-checker (P1).

### Operational reliability — recurring usage
5. agent monitoring — NEW. Broadest recurring-usage phrasing; nearest cron-monitor-watchdog; adjacent gap #12 ai agent observability. Probe live first.
6. safe retry — existing gap #4 (leader skillet-retry-safety, 3 results). Extend api-retry-idempotency.
7. webhook retry — existing gap #5 (4 results). Extend webhook-replay-guard / api-retry-idempotency.
8. retry failed task — existing gap #6. failure recovery — gap #7. workflow reliability — gap #8.

### Commercial verification — monetization
9. payment verification — NEW (generic form; gap #9 x402 payment verification is the qualified form, keep both). Nearest arc-payment-guard flagship.
10. duplicate transactions — NEW. Substantive core is Retry Check DUPLICATE_RISK determination via api-retry-idempotency; positioning extension first, new instrument only if live probe shows no presence after retitle.
11. Paid Retry Check door: offer live on /desk and /services ($0.03/determination test price, endpoint in build, not claimed live); every reliability/verification listing footer points to it.

## Carried gaps from PR #30 search-gaps.md (15 total, no ARC in top 20 at probe)

9. x402 payment verification. 10. agent wallet guard. 11. llm cost tracker. 12. ai agent observability. 13. stripe webhook verification. 14. github pr review agent. 15. rag evaluation. (Gaps 1-8 are in the priority sections above.)

## Positioning remainder

- 127 listings (190 needing positioning work minus 63 in PR #30 patch) remain queued for positioning improvements in download order, after the priority query entries above. Source data: positioning-improvements.json method in PR #30 AUDIT.md; regenerate from live census before executing so stale ranks are not acted on.

## Empty-query triage (279 no-result searches)

- Do not publish into the 279 as a wave. Triage each candidate: territory only if it matches buyer vocabulary from the 221 returning searches, names a job an operator would pay to have checked, and has a near-neighbor query returning results. Dead queries stay unpublished.
