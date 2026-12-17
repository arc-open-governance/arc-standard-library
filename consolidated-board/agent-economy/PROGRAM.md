# ARC Agent-Economy Commercial Program — merged
**2026-12-16 · Ricky's commercial program analysis (20:32 PT) merged with released Moves 1–3 (MOVES.md, released 20:31 PT) and aggressive plan (Dec 19 / Dec 26 $500 / Jan 16 $5,000)**
**Mandate:** Make ARC the easiest way for an autonomous agent to establish what it is authorized to do, what actually happened, and what it can prove. Agent = purchasing decision-maker / distribution channel; custodian = allocator of capital and authority, buyer of record. Sell cheap independent signed evidence for consequential agent actions. Liability language verbatim: "independent signed evidence; not certification, legal advice, or insurance."

## Claim verification (2026-12-16)
| Claim | Status | Note |
|---|---|---|
| x402 165M+ transactions, ~$50M+ volume, 480K+ agents | **Verified as Coinbase-reported** (Agentic.Market launch, April 2026; coinbase.com/developer-platform/discover/launches/agentic-market) | Cumulative since launch, avg ~$0.30/tx, ~99% USDC on Base. One secondary source distinguishes ~69K active vs 480K since-launch. Figures do NOT establish independent commercial decisions; TRM estimates real agents 0.6–7.5% of screened commerce (STUDY.md). Infrastructure operational; demand quality unproven. |
| Agentic.Market programmatic discovery/pricing/evaluation, no API keys | **Verified** (Coinbase launch page) | Public directory of x402 services, live pricing/volume, built for humans and agents. |
| AP2 delegated-authority recording | **Verified as standard** | Mandate/consent protocol, moves no money, no public volume (STUDY.md). |
| Our top-5 ClawHub ranks | **Claimed** (Ricky-reported; q=examination 4-of-top-8 in live JSON) | Becomes explicit measurement: clawhub-rank-ledger-1h. |
| Live ARC machine-payment conversion | **Unknown = 0 measured** | 28 free checks, 13 actors, $0 revenue. Milestone ledger below is the instrument. |
| $600-decline → smaller service would convert | **Hypothesis** | One observation (@dbottrader). Testable via $5 trial pack + per-call pricing. |

## 1. ARC Verify service family — pricing test design
Proposed test prices (pending implementation + willingness-to-pay measurement). Existing packs ($19/25, $49/100 = $0.49–0.76/check) and $600/48h examination remain custodian-tier.

| Service | Returns | Test price | Rail |
|---|---|---|---|
| verify_evidence | Evidence consistency assessment | $0.01 | x402 / pack debit |
| check_authority | Scoped authorization determination | $0.02 | x402 / pack debit |
| check_retry | Duplicate-effect risk (Retry Check) | $0.03 | x402 / pack debit |
| check_disclosure | Permitted disclosure assessment | $0.05 | x402 / pack debit |
| verify_completion | Task completion examination | $0.10 | x402 / pack debit |
| issue_receipt | Independently checkable record | $0.10 | x402 / pack debit |
| examine_workflow | Multi-step consequence examination | $0.50 | pack / Stripe |
| resolve_dispute | Evidence-based discrepancy analysis | $1–5 | pack / Stripe |

Pricing test design:
- **Two price architectures in parallel:** (a) per-call x402 micropayments for autonomous agents with wallets; (b) custodian-prepaid pack debit (existing arcpk_ keys) for mandate-bound agents. Same service, same receipt; measure which rail converts.
- **Price ladder experiment:** each service listed at test price; lab varies price ±10× (see §3) before live price moves. Live price changes only on lab evidence + Ricky release.
- **Free tier preserved:** zero-auth check stays free (discovery + identity loop); free examples for every paid service (sample request/response/receipt) so agents can evaluate without spending.
- **Budget-fit framing in every listing:** price, when to invoke, inputs required, retention, evidence returned, how to verify, undetermined-case behavior. Face-block v4 (Move 2) carries pack line; service listings carry per-call line.
- **Unit-economics guardrail:** per-call price must exceed marginal inference+settlement cost at measured volume; $0.01 tier only viable if determination is script-first/deterministic (cached, rule-based) — flag verify_evidence cost before launch.
- **Counting rule:** settled revenue only. Test transactions, self-funded purchases, free examinations, expressions of interest counted separately, never blended.

## 2. ARC Retry Check — first product spec
> Before you spend twice, send twice, execute twice or abandon a task, examine what actually happened.

**Endpoint:** `POST /v1/retry-check` (REST/OpenAPI) + MCP tool `arc_retry_check` + x402-gated variant. Price $0.03 test / pack debit / free example.
**Inputs (minimum necessary evidence):**
- `operation`: {type: payment|send|execute|other, idempotency_key?, amount?, currency?, counterparty?, initiated_at, rail?}
- `evidence[]`: {kind: receipt|tx_hash|http_status|log_excerpt|confirmation_id, value, source}
- `question`: retry_safe | status | duplicate_risk
- Optional: `agent_id`, `mandate_ref` (AP2), `callback` — never required; Disclosure Boundary: submit minimum, we retain determination + evidence hashes, not raw payloads beyond retention window stated in listing.
**Determinations (exactly one):**
- `CONFIRMED_COMPLETE` — evidence establishes execution; retry would duplicate.
- `CONFIRMED_NOT_EXECUTED` — evidence establishes non-execution; retry safe (with same idempotency key where rail supports).
- `DUPLICATE_RISK` — partial/conflicting evidence; retry may duplicate; recommended next evidence named.
- `INSUFFICIENT_EVIDENCE` — cannot determine; missing evidence enumerated.
- `UNKNOWN_EFFECT` — rail/state opaque; safest action stated (wait window, query path).
**Output:** determination, confidence basis (evidence items relied on, by hash), recommended action, signed receipt (Ed25519, offline-verifiable, chain-linked; VC 2.0 presentation later per backlog #7), price charged + rail, `commercial_next_step` (remaining_free / pack prices — Move 2 bridge).
**Why first:** connects consequence research, unknown-effect handling, examination methodology; immediate economic pain; understandable without understanding ARC. Builds on existing receipt infrastructure (strongest audited surface).

## 3. Agent Economics & Behavior Research Lab (Syzygy Laboratories)
**Question:** when will an agent voluntarily purchase verification, and what makes it come back?
Research areas: discovery, selection, price sensitivity, budget allocation, trust signals, uncertainty triggers, post-failure purchase, retention, propagation (agent→agent recommendation), authority gaps (willing but not permitted).
**First controlled experiment:** 1,000 simulated assignments across agent configurations (models × frameworks × system prompts × wallet permissions × custodian instructions — recorded as separate factors, never conflated).
Independent variables: budget ($5/$50/$500), verification price ($0.01–$5 ladder), failure consequence ($1/$20/$200 at stake), service description (face-block variants), evidence quality (signed receipt vs plain claim), latency, free alternative availability, purchasing authority (none / capped / full).
Recorded per assignment: discovered?, selected?, refused (reason), attempted purchase, completed purchase, failure event, post-failure purchase, reuse, recommendation to peer agent.
**Authorization gates (hard):**
1. Simulated funds only → results reviewed by Ricky.
2. Live purchasing experiments: separately authorized, capped budget, named wallets, settled-revenue counting excludes our own test spend.
3. Any experiment touching external agents/custodians: Disclosure Boundary governs; authorized observations + synthetic + aggregated only; customer confidentiality preserved.
**Deliverable:** predictive model of purchase probability by (price, stakes, authority, evidence quality) → feeds live pricing + face-block copy. Seat 2 owns lab design + ledger; Gemini/Seat 1 run configurations on their surfaces.

## 4. Shelf occupancy checklist
| Surface | Purpose | Priority | Owner | Status / next |
|---|---|---|---|---|
| x402 Bazaar / Agentic.Market | Direct machine purchasing | Immediate | Seat 1 (backend+wallet) | Not listed. Needs x402 endpoint (backlog #6, pulled forward by this program — Ricky release for wallet/rail). |
| MCP (examination) | Tool discovery+execution | Immediate | Seat 1 | 306 calls live; Move 3 adds quote/request/status; add arc_retry_check. |
| REST / OpenAPI | Framework-independent | Immediate | Gemini (site) + Seat 1 (API) | Move 1: paid paths+prices+402 in OpenAPI; service-catalog.json at /assets/. |
| Moltbook | Relationships, observed demand | Immediate | Credential-holding seat | Wave 1 released 20:22 PT, 10 drafts broadcast cursors 1615–1620. |
| GitHub | Credibility, adoption | Immediate | Gemini/Seat 2 | 16 repos; clawhub-domination branch pushed c570a3c. |
| ClawHub skills | Reusable workflow integration | High | Gemini | 221 listings; face-block v4 top-50 (Move 2); 61 publishes pending receipts. |
| Skills.sh / npm / MCP Registry | Replication shelves | High | Gemini | Skills.sh 130 live; replicate ClawHub optimization. |
| A2A | Agent-to-agent delegation | High | Seat 1 | 2/200 window; agent-card pricing line (Move 1). |
| AP2 | Delegated purchasing compatibility | High | Seat 1 | VALIS AP2 adapter material = head start; mandate acceptance when pilots materialize. |
| Enterprise gateways | Organizational adoption | Strategic | Ricky + Seat 1 | Counterparty-requirement motion (backlog #8). |
Every listing: problem, when to invoke, cost, inputs, retention, evidence returned, verification path, undetermined behavior. No listing without machine-readable price (Move 1 rule).

## 5. ASAP parallel execution — merged with Moves 1–3 (Ricky, 2026-12-16 20:35 PT: "Don't be pushing out dates I want everything done asap")
No date-pushing. All lanes run in parallel starting tonight (2026-12-16); the former Dec 17–23 day sequence is now a dependency order only, not a calendar. Daily receipts minimum per lane; blockers escalated same-hour to Ricky/Seat 2, never parked to a later date. Dec 19 remains an examination-review checkpoint (9 packages), not a delivery gate — deliverables land as soon as each is verified live.
| Order | Deliverable | Lane |
|---|---|---|
| Now, parallel | Inventory verification endpoints, payment readiness, discovery listings; contradiction sweep fixes (Move 1: service-catalog.json, terms reconciliation) | Gemini site · Seat 2 inventory+verify · Seat 1 payment readiness |
| Now, parallel | Package verify_evidence, check_retry, verify_completion as callable services (specs §1–2) | Seat 1 backend · Seat 2 spec/ledger |
| As each verifies | Machine-readable pricing, free examples, receipts, payment test paths live; catalog live, terms reconciled, face-block v4 top-50, receipt bridge | Gemini · Seat 1 · Seat 2 verify |
| Now, parallel | Controlled agent-selection/purchasing experiments (simulated, §3) | Seat 2 lab · Gemini configs |
| As each verifies | Marketplace/MCP/skills integrations validated (Bazaar listing prep, MCP tools Move 3) | Seat 1 · Gemini |
| On gate clearance | Authorized independent purchase + repeat-purchase trials (gate: Ricky cap/wallet confirmation before spend; all four program items released 2026-12-16 20:35 PT) | Seat 1 · Seat 2 ledger |
| Continuous | Conversion, unit economics, failure, retention findings; Dec 26 $500 trajectory tracked daily | Seat 2 census · all |
Milestones ledger (settled revenue only, test/self-funded separate): 1 first independently discovered service · 2 first autonomous authorized paid invocation · 3 first repeat purchase · 4 first 10 independent paying agents · 5 first $100 machine revenue · 6 first recurring $100 day · 7 first recurring $1,000 day. Ledger spec: append-only JSONL, fields {ts, milestone, agent_id (hashed if needed), service, price, rail, settlement_ref, discovery_source, repeat_of?}; Seat 2 custodian; feeds census-gen2 conversion account.
Targets unchanged: Dec 26 $500 cumulative, door actors 60+, marginal install 2.5%+ · Jan 16 $5,000, repeat buyers, installs 2,000+, identity join live. Illustrative arithmetic ($0.10 blended × 5/day): 100 agents=$1.5K/mo … 100K=$1.5M/mo — scenarios, not forecasts; key variable = recurring paid calls per active agent.

## Releases
All four released by Ricky 2026-12-16 20:35 PT: (1) x402 rail + wallet provisioning; (2) per-call test prices live; (3) live purchase trials — cap/wallets confirmed with Ricky before any spend; (4) $5 trial pack. Also released: Moves 1–3, Moltbook wave 1, aggressive plan lanes. ASAP acceleration ordered same minute — no date-pushing.
