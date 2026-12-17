# ARC ClawHub Scorecard — 2026-12-16 evening reading (verified)

**Status: VERIFIED against source files (not a fresh live pull).** Sources:
`trust-audit-2026-12-16.json` (generated 2026-12-17T02:53:34Z, clawhub.ai
`/skills/{slug}` + `/scan`, all 221) and `data/rank-ledger-latest.json`
(2026-12-17T02:56:17Z, 150 queries). Downloads = retrieval events, never users.
Installs = reported telemetry, incomplete. Unknown = null, never zero.

## Verification table

| Claim | Claimed | Recomputed | Verdict |
|---|---:|---:|---|
| Published instruments | 221 | 221 catalog rows (+2 missing heroes excluded) | ✅ exact |
| Gross downloads | 19,294 | 19,294 | ✅ exact |
| Reported installs | 209 | 209 | ✅ exact |
| Clean scanner verdicts | 205 | 205 clean / 16 suspicious / 0 other | ✅ exact |
| Clean catalog % | 92.8% | 205/221 = 92.76% | ✅ exact (rounded) |
| Search terms examined | 150 | 150 (150 OK) | ✅ exact |
| First-place positions | 24 | 24 queries with ARC rank 1 | ✅ exact |
| Top-five positions | 80 | 80 slots across 52 queries | ✅ exact |
| Alignment verification 1–18 | 18 consecutive | ranks [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18], result_count 18, all ARC | ✅ exact — note: only 18 results returned, so ARC = 100% of returned set |
| Precedents (pos-) | 133 | 133 | ✅ exact |
| Precedent downloads | 11,216 | 11,216 (58.1% of gross) | ✅ exact |
| Precedent installs | 148 | 148 (70.8% of reported) | ✅ exact |
| Precedent clean | 100% | 133/133 clean, 0 suspicious | ✅ exact |
| Buyer/non-pos | 88 / 8,078 / 61 / 72 clean / 16 susp. | 88 / 8,078 / 61 / 72 / 16 | ✅ exact |
| Precedent installs/100 dl | 1.32 | 1.320 | ✅ exact |
| Buyer installs/100 dl | 0.76 | 0.755 | ✅ exact |
| Precedent ratio advantage | ~+75% | ratio 1.747× = +74.7% | ✅ exact arithmetic; cause NOT established (see report) |
| Suspicious exposure | 16 / 18.2% buyer / 1,444 dl / 10 inst | 16 / 18.2% / 1,444 / 10 | ✅ exact |
| Critical / High scanner ratings | 2 / 4 | Skillspector severity among flagged: {'LOW': 1, 'MEDIUM': 9, 'CRITICAL': 2, 'HIGH': 4} | ✅ exact |
| Stars | 0 (88 cohort) | 0 catalog-wide | ✅ exact, stronger |
| Trending placements | 0 | trending ARC ranks [] | ✅ absent |

No scorecard number failed verification. Two framing cautions, not corrections:
(1) alignment-verification 1–18 is 18 of 18 returned — category occupation of a
thin result set, weighted differently from retry #1 of 20; report both separately.
(2) "Open Alignment Values published as pos- precedents 133" — the 133 are
precedent packages; do not equate 133 packages with 133 of the 350 Values
without a slug→value_id mapping (not in these source files; unknown).

## Territories (recomputed)

| Territory | Queries | Top-5 queries | Coverage | Top-5 slots | Firsts |
|---|---:|---:|---:|---:|---:|
| transaction-integrity | 29 | 15 | 51.7% | 23 | 9 |
| agent-governance | 29 | 10 | 34.5% | 15 | 5 |
| autonomous-authority | 30 | 10 | 33.3% | 16 | 6 |
| evidence-integrity | 32 | 10 | 31.2% | 18 | 0 |
| operational-reliability | 30 | 7 | 23.3% | 8 | 4 |

Transaction integrity + autonomous authority = 15/24 firsts = 62.5% ✅.

## Baseline frozen
This reading is the Dec 16 baseline. Benchmark-31 frozen (54.8% top-5 coverage,
29 slots, 3 firsts); expansion-119 separate. Sustained verified use governs
whenever download growth conflicts with utility growth.
