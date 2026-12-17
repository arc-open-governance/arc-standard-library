# Milestone — 2026-12-16: ARC's first comprehensive baseline
**Distribution · Scientific adoption · Economic activity — preserved.**
Distribution program began 2026-12-04. Downloads = retrieval events, never
users. Installs = reported telemetry, incomplete. Unknown = null, never zero.
Claimed never blended with verified. This file freezes the baseline against
which future researchers, partners, and investors evaluate development.

## 1. Baseline (Dec 16, 2026 evening PT)
| Metric | Standing | Source |
|---|---:|---|
| Registered cases | 7,005 | signed figures / distribution-history |
| Published instruments | 221 | trust audit census |
| Open Alignment Values | 350 | OAV registry, digest-verified 350/350 |
| Gross downloads | 19,294 | trust audit = distribution-history |
| Reported installs | 209 | trust audit |
| First-place search positions | 24 (of 150 queries) | rank ledger 2026-12-17T02:56Z |
| Top-five search positions | 80 slots / 52 queries | rank ledger |
| Alignment verification | ranks 1–18 consecutive (18/18 returned) | rank ledger — thin set, weighted separately |
| Clean scanner verdicts | 205/221 = 92.8% | trust audit |
| Verified downstream implementations | 13 | census/analysis (early evidence) |
| Examination calls | 306 | project-breakout |
| Free checks | 28 (13 door actors, 2 filings) | door telemetry |
| Commercial revenue | $0 | observed |
| Catalog growth Dec15→16 | 91 → 221 = +142.9% | distribution-history |
| Precedent cohort | 133 listings, 11,216 dl (58.1%), 148 installs (70.8%), 133/133 clean | trust audit |
| Buyer cohort | 88 listings, 8,078 dl, 61 installs, 72 clean / 16 suspicious | trust audit |
| Benchmark-31 (frozen) | 87.1% top-20, 54.8% top-5 queries, 29 slots, 3 firsts | rank ledger |

Sequence preserved: alignment research distributed into an autonomous-agent
ecosystem, measurable visibility established, own defects identified
(16 suspicious, assurance>evidence), examination machinery built — all
before commercial revenue.

## 2. Evidence index (SHA-256 at preservation)
| File | sha256 |
|---|---|
| SCORECARD-2026-12-16.md | 076d4524cc15835e7ee9c53ec6e0a28d19e510bd951243417f7e9abd86f4f32f |
| RECORDS-AND-TARGETS-2026-12-16.md | 39f66153f3c28ad46fab321bb32c7bbf7f47227dcf630cd950b0d2bb92aaa897 |
| records.json | c8767307d36d461d0ce0458cd9d940a6b37f1c0cff016b7d42c23910306c6f35 |
| trust-audit-2026-12-16.json | ada2b740ca9f7a6d122e58ad63e20e7a268bf76df5d1f9018856a1a8ed87cf44 |
| data/rank-ledger-latest.json (150q) | 13dc2a2c0d68a4c6e8773514b172be766e9403e5ca2bf358dd50ccb7470dceb2 |
| ALIGNMENT-MATRIX-2026-12-16.md (pre-update) | 6df57b8fddaf83a86427b260c8941fe13c289faf0c9b83e786ce3621ab08ddba |
Reproduction: `rank-ledger.py`, `trust-audit.py`, `records.py --check`
(baseline reproduces exactly). Live surfaces: arcopengovernance.org/assets/
distribution-history.json, clawhub.ai/api/v1/search|skills|trending.

## 3. Valuation framework (evidence-graded, no dollar figure asserted)
Grades: Verified-live / Observed / Derived / Claimed / Unknown.
| Component | Evidence Dec 16 | Grade | What strengthens it |
|---|---|---|---|
| Intellectual capital | 350 OAV, 556-entry record/261 contributors, research corpus | Observed | Independent implementation/citation |
| Distribution capability | 221 listings, 19,294 dl, 24 firsts/80 top-5 | Verified-live | Sustained ranks 7/30d, trending entry |
| Production velocity | 91→221 in one interval (+142.9%), 35+10 packages built/tested in a day | Observed | Velocity at quality (clean %) sustained |
| Category positioning | Alignment verification 1–18; retry/permissions/governance-audit contested firsts | Verified-live (thin vs contested separate) | Demand following supply; contested firsts 3→more |
| Independent implementation | 13 downstream implementations | Observed (early) | 50 new (30d stretch), receipts joined |
| Sustained adoption | 209 installs, 13 door actors, repeat checks 2.2/actor | Derived, incomplete | Attributable histories, retention |
| Operational dependence | — | Unestablished | Workflows that break without ARC, evidenced |
| Economic impact | — | Unquantified | Avoided-loss / GGV from joined receipts |
| Commercial capture | $0 | Verified | First paid pack/exam, repeat buyers |
| Recursive productivity | Self-examination loop operating (audit→remediation→tests) | Claimed→Observed pending rescan | Record-4 metrics controlled (Lane B) |

### Anti-double-count rules
1. One activity, one primary ledger: a download is distribution, not
   adoption; an install is adoption signal, not revenue; a receipt is
   evidence, counted once in GGV.
2. Publisher-total vs single-skill never blended; thin-set firsts never
   weighted as contested firsts.
3. Precedent packages (133) ≠ Values (350) without slug→value_id mapping.
4. Stretch targets are objectives, never projections or valuation inputs.
5. Downloads never users; installs never unique actors without identity join.
6. Revenue counted at capture (paid), not pipeline, not proposed pricing.
7. Same actor across counters counted once only via voluntary receipt join.

## 4. Knowledge-layer hypothesis test plan
Observation (normalized): precedents 84.33 dl/listing, 1.11 installs/listing,
1.32 installs/100 dl, 100% clean; buyer 91.80, 0.69, 0.76, 81.8% clean.
Precedents +60.5% installs/listing, +74.7% installs/100 dl, 70.8% of installs.
Hypothesis H1: agents/operators find underlying alignment knowledge
independently useful; OAV as product category in own right.
Confounds already observed: install floor (all 133 pos ≥1 install, max=2
catalog-wide; 35/88 buyer =0) — above-baseline installs pos 15 vs buyer 8,
advantage largely disappears; scanner status; age unknown.

Controls required before attributing to preference:
- Publication date/age per slug (API createdAt) → installs per listing-day.
- Scanner status stratum (clean-only cohort comparison).
- Automation share by cohort (retrieval pattern audit; ~37% overall known,
  cohort split unknown).
- Install counting: floor/cap/self/test/bundle provisioning — telemetry
  lockstep test (uniform 2-install top-8), publisher-account exclusion.
- Exposure: search rank/impressions per slug (buyer vocab gets retrieval
  that may be automated; precedents may get deliberate retrieval).
- Slug→value_id mapping to test Value-level demand vs package-level.

Settling tests (in order):
1. Age-normalized, clean-only, floor-excluded recomputation. If advantage
   survives → H1 strengthened; if not → telemetry artifact, say so.
2. Receipt-joined attributable histories: precedent install → execution →
   return use (first-100 complete histories milestone).
3. Matched-pair A/B: same property as precedent package vs buyer instrument,
   marginal install + execution rate (cohorts T1/T2 infrastructure exists).
4. Demand probe: alignment-verification query volume / click-through as
   vocabulary develops; supply concentration → demand concentration?
Decision rule: OAV-as-category investment scales only if (1) survives and
(2) shows repeat voluntary use. Sustained verified use governs.

## 5. Operating rule (revised flatness)
Every unexpected plateau triggers same-day investigation; cause unknown
until evidence establishes it (measurement delay, platform change, automation,
insufficient demand, relevance, trust, friction, repeat utility). Willingness
to find insufficient demand is a competitive advantage — redirect resources.
