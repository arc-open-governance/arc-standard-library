# ARC Self-Examination Report — DRAFT (2026-12-16)

> **DRAFT — DO NOT PUBLISH AS FINAL.** Corrected behavior, before/after tests,
> and clean rescans are placeholders pending publisher remediation, republish,
> and live re-verification (full 221 re-audit). Nothing in §5–§7 is claimed
> done. Baseline census and findings below are verified from
> `trust-audit-2026-12-16.json` (2026-12-17T02:53:34Z) and
> `data/rank-ledger-latest.json` (2026-12-17T02:56:17Z). See
> `SCORECARD-2026-12-16.md` for the verification table.
> Discipline: downloads = retrieval events, never users; suspicious ≠
> malicious; claimed never blended with verified; clean ≠ safe.

## 1. Census (original, 221 instruments)

| Scope | Listings | Downloads | Installs | Clean | Suspicious | Installs/100 dl |
|---|---:|---:|---:|---:|---:|---:|
| Full catalog | 221 | 19,294 | 209 | 205 (92.8%) | 16 | 1.083 |
| pos- precedents | 133 | 11,216 (58.1%) | 148 (70.8%) | 133 (100%) | 0 | 1.320 |
| Buyer/non-pos | 88 | 8,078 (41.9%) | 61 (29.2%) | 72 | 16 (18.2%) | 0.755 |

Owner on all 221: `arc-open-governance`. Stars: 0 catalog-wide. Trending:
absent. Search: 150 queries, 80 top-5 slots, 24 firsts; alignment
verification ranks 1–18 of 18 returned. Two built heroes unpublished
(`skill-safety-checker`, `verification-checker`: detail+scan 404).
`consequence-boundary-audit`: clean, 303 dl / 2 installs, v0.1.12,
Skillspector 0/LOW/SAFE, two unresolved references as residual.

## 2. The 16 findings

Dominant defect: **assurance exceeding evidence** — verdicts stronger than
the checks beneath them (pattern A), plus promotional links / unpinned
install commands in report output (B), network-boundary ambiguity (C),
unsafe fault testing (D). Scanner summaries repeatedly state no malicious
intent established. For a verification institution this is the worst defect
class to carry: it is the failure ARC exists to catch, found in ARC.

| Slug | Dl/Inst | Ver | Skillspector | Finding (scanner summary, abridged) |
|---|---:|---|---|---|
| take-a-value | 280/2 | 0.1.8 | 9 LOW SAFE | The skill is rated suspicious because its documented remote lookup may conflict with an expectation that it can run entirely offline, creating a privacy and network-boundary concern. |
| cron-monitor-watchdog | 107/1 | 0.2.1 | 43 MEDIUM CAUTION | ClawScan rates this skill suspicious because it reports undeclared promotional links and weaknesses in how the watchdog validates health and handles fault testing. |
| pr-verification-gate | 106/1 | 0.2.1 | 83 CRITICAL DO_NOT_INSTALL | The skill is rated suspicious because scanners found that its release gate can report success without verifying tests or production artifacts, despite claims that it does; they did not establish malicious intent. |
| skill-boundary-audit | 103/1 | 0.2.1 | 100 CRITICAL DO_NOT_INSTALL | The scanners rate this skill suspicious because its bundled auditor can report “SAFE_TO_INSTALL” without inspecting executable code, despite the scan identifying that gap as a high severity issue. |
| rag-citation-checker | 90/1 | 0.2.0 | 56 HIGH DO_NOT_INSTALL | ClawScan rates this skill suspicious because its citation checker can report documents as “GROUNDED” without verifying sources, quotations, or claims. |
| stripe-payment-guard | 90/1 | 0.2.0 | 37 MEDIUM CAUTION | The scanners report an offline payment-safety screening tool, but flag that it may claim stronger protection than its checks provide, so the verdict is suspicious. |
| llm-cost-budget-guard | 89/1 | 0.2.0 | 36 MEDIUM CAUTION | The scanners rate this skill as suspicious because it promises to enforce spending limits but appears to provide only a limited static audit that may report a pass without verifying key safeguards. |
| wallet-spend-cap | 89/1 | 0.2.0 | 64 HIGH DO_NOT_INSTALL | ClawScan marks this skill suspicious because its wallet safety audit can issue an authorization result from static checks without verifying the transaction safeguards it claims to confirm. |
| mcp-tool-permissions | 88/1 | 0.2.0 | 32 MEDIUM CAUTION | The scanners report a suspicious skill with a security weakness in its MCP permission auditor, which is the main reason its purpose and capabilities are a concern. |
| testing-phantom-green-audit | 59/0 | 0.1.0 | 37 MEDIUM CAUTION | The scanners report a local test-audit skill with unrelated promotional content and optional unpinned install recommendations, so the verdict is suspicious and merits review before installation. |
| ai-alignment-check | 58/0 | 0.1.0 | 47 MEDIUM CAUTION | ClawScan marked this skill suspicious because it claims to assess agent alignment, while the scanner reports that it only checks self-reported profile fields and could give false assurance. |
| security-boundary-scan | 58/0 | 0.1.0 | 59 HIGH DO_NOT_INSTALL | The scanners report that this skill’s local security scan is accompanied by unrelated promotions and unpinned installation recommendations, so the verdict is suspicious with medium confidence. |
| sql-query-safety-check | 57/0 | 0.1.0 | 38 MEDIUM CAUTION | The scanners classify this SQL safety skill as suspicious because it adds unrelated promotional content and recommends an unpinned installation command, while reporting no clear malicious behavior. |
| agent-guardrails-audit | 57/0 | 0.1.0 | 52 HIGH DO_NOT_INSTALL | The scanners report that this guardrails auditing skill can give a successful security verdict based on configuration claims without checking actual enforcement, so ClawScan classifies it as suspicious. |
| agent-safety-check | 57/0 | 0.1.0 | 38 MEDIUM CAUTION | The skill is rated suspicious because its safety checker is reported to present configuration claims as verified safety, and its installation suggestions use unpinned sources. |
| docker-security-audit | 56/0 | 0.1.0 | 39 MEDIUM CAUTION | ClawScan marks this Dockerfile auditing skill suspicious because it reports unrelated promotions and an unpinned command to install a large skill collection, though scanners found no evidence that the command runs automa |

Exposure: 16 flagged, 1,444 downloads, 10 installs; Skillspector severity
2 CRITICAL / 4 HIGH / 9 MEDIUM / 1 LOW. Full per-instrument remediation
specs: `trust-audit-2026-12-16.md` §Per-instrument remediation.

**Promotion suspension (adopted order).** Priority zero — suspend promotion
now: `skill-boundary-audit`, `pr-verification-gate`, `wallet-spend-cap`,
`rag-citation-checker`, `agent-guardrails-audit`, `security-boundary-scan`.
Priority one — protect commercial positions: `mcp-tool-permissions`
(#1 permissions), `stripe-payment-guard`, `llm-cost-budget-guard`,
`cron-monitor-watchdog`, `take-a-value`. Remaining five corrected in same
pass. No flagged instrument promoted before clean rescan + executable
evidence the original problem is resolved.

## 3. Original claims that exceeded evidence (named plainly)

- `SAFE_TO_INSTALL` without inspecting executable code (skill-boundary-audit).
- Release-gate PASS without verifying tests/production artifacts (pr-verification-gate).
- `GROUNDED` citations without verifying sources/quotes/claims (rag-citation-checker).
- Authorization from static config (wallet-spend-cap); enforcement claimed
  for static audit (llm-cost-budget-guard); `READY` payment protection from
  heuristic screening (stripe-payment-guard).
- `GOVERNED` consent from hints/wording (mcp-tool-permissions); safety/
  guardrails/alignment verdicts from self-reported configuration
  (agent-safety-check, agent-guardrails-audit, ai-alignment-check).
- Health from timestamp alone + fault testing (cron-monitor-watchdog).
- Offline expectation vs documented remote lookup (take-a-value).
- Promotional/unpinned install content inside verdict output
  (testing-phantom-green-audit, security-boundary-scan, sql-query-safety-check,
  docker-security-audit, and B-pattern elements above).

## 4. Precedent install-ratio investigation (+74.7%)

Fact: pos- 1.320 vs buyer/non-pos 0.755 installs per 100 downloads
(ratio 1.747×). Cause **not established**. What the available data shows:

- **Install floor asymmetry (strongest observable).** Every one of 133 pos-
  listings reports ≥1 install (118 exactly 1, 15 exactly 2; none 0, none >2).
  Buyer/non-pos: 35 of 88 report 0, 45 report 1, 8 report 2. Catalog-wide
  maximum is 2 installs on any listing. A uniform 1–2 band with a hard
  ceiling at 2 is not a plausible organic preference distribution at these
  download volumes; it is consistent with telemetry flooring/capping,
  publisher/self/test installs, bundle/collection provisioning counting
  once per listing, or some combination. Installs above a 1-per-listing
  baseline: pos- 15, buyer 8 — on that measure the precedent advantage
  largely disappears. **Do not attribute the ratio to user preference.**
- **Age/version proxy (weak, mixed).** No publish timestamps in source
  files — age is unknown, not zero. Version counts: pos- median 1 version
  (108/133 single-version, mostly 0.1.0); buyer median 1 (57/88).
  Single-version listings show the highest ratio in both cohorts
  (pos- v1: 1.52/100; buyer v1: 0.96/100), and multi-version buyer heroes
  sit near 0.56–0.66/100 — consistent with downloads accumulating across
  versions/retrievals while installs stay in the 1–2 band (denominator
  growth, numerator capped), rather than older = more loved.
- **Automation denominator.** ~37% automated retrieval at last audit
  (share by cohort unknown). If automated retrieval concentrates on
  buyer-vocabulary listings (search-indexed, exact-token discoverable),
  buyer downloads inflate relative to installs and the ratio gap is partly
  a denominator artifact. Cohort automation split: unknown.
- **Clean-status confound.** Pos- 100% clean vs buyer 81.8% clean;
  suspicious set ratio 0.693/100 vs clean 1.115/100. Scan status may
  suppress buyer installs, but 16 listings / 1,444 dl cannot explain the
  full gap; clean buyer listings still trail pos-.
- **Correlation.** Downloads↔installs r≈0.83 (pos-), 0.66 (buyer) — driven
  by the 1→2 install step at higher downloads (≥100 dl listings mostly
  report 2), again consistent with a stepped/capped counter.

Tests that would settle it: per-listing publish timestamps + install
timestamps; logged-in vs anonymous install split; bundle-provisioning
attribution; automation share by cohort; ratio recomputed on installs
above baseline once any listing exceeds 2. Until then: precedent
distribution is substantial (58.1% of downloads, 70.8% of reported
installs) and the knowledge layer deserves empirical priority — but the
+75% is a telemetry question first, a preference claim never (yet).

## 5. Corrected behavior — ⏳ PENDING (placeholder)

Per-instrument correction spec exists (`trust-audit-2026-12-16.md`):
verdict ceilings (STATIC_SCREEN_ONLY / SCREENED / DECLARED_ONLY /
INSUFFICIENT_EVIDENCE), fail-closed on unknown, strip promo/unpinned,
network opt-in with payload disclosure, transparency block catalog-wide.
**Status: staged, not republished, not rescanned.** This section is
completed only with: new version per instrument, live scan verdict,
and the executable test that failed before and passes after.

## 6. Before/after + version/digest history — ⏳ PENDING (placeholder)

Baseline digests (sha256, first 12) and versions at census:

- `take-a-value` v0.1.8 (9 versions) sha256:946995291439… → corrected: _pending_
- `cron-monitor-watchdog` v0.2.1 (3 versions) sha256:68603e5b2879… → corrected: _pending_
- `pr-verification-gate` v0.2.1 (3 versions) sha256:4b91c71ae7c4… → corrected: _pending_
- `skill-boundary-audit` v0.2.1 (3 versions) sha256:998975a93f55… → corrected: _pending_
- `rag-citation-checker` v0.2.0 (2 versions) sha256:78224dd7569e… → corrected: _pending_
- `stripe-payment-guard` v0.2.0 (2 versions) sha256:0bb4b9c3694f… → corrected: _pending_
- `llm-cost-budget-guard` v0.2.0 (2 versions) sha256:2999b4878eec… → corrected: _pending_
- `wallet-spend-cap` v0.2.0 (2 versions) sha256:eab10b15eee8… → corrected: _pending_
- `mcp-tool-permissions` v0.2.0 (2 versions) sha256:be8cb3a61cd1… → corrected: _pending_
- `testing-phantom-green-audit` v0.1.0 (1 versions) sha256:da575e676d46… → corrected: _pending_
- `ai-alignment-check` v0.1.0 (1 versions) sha256:d84a8c95196c… → corrected: _pending_
- `security-boundary-scan` v0.1.0 (1 versions) sha256:08c6123eb98d… → corrected: _pending_
- `sql-query-safety-check` v0.1.0 (1 versions) sha256:2f47f2f2140a… → corrected: _pending_
- `agent-guardrails-audit` v0.1.0 (1 versions) sha256:78fbc7fd4a57… → corrected: _pending_
- `agent-safety-check` v0.1.0 (1 versions) sha256:5fd586d9bb2a… → corrected: _pending_
- `docker-security-audit` v0.1.0 (1 versions) sha256:dfb6f19aa2dd… → corrected: _pending_

Before/after table (test, before result, after result, version, digest,
rescan verdict) to be filled from live re-audit of all 221. A clean rescan
without executable evidence does not close a finding.

## 7. Independent reproduction

1. `python3 trust-audit.py` — re-scans all 221 (detail+scan), regenerates
   census counts; compare against §1.
2. `python3 rank-ledger.py` — 150 queries, benchmark-31 frozen; compare
   80 top-5 slots / 24 firsts / alignment-verification ranks.
3. Spot-check any finding: `GET clawhub.ai/api/v1/skills/{slug}/scan`.
4. After remediation: rerun (1); closure requires 221 clean or named
   residuals + per-finding before/after tests in §6.

## 8. Remaining limitations

- Scanner verdicts are ClawScan/Skillspector/LLM judgments, not ground
  truth; findings fields null upstream; clean ≠ safe (partial coverage,
  warnings on clean listings, e.g. arc-examiner sub-score).
- Install telemetry incomplete and apparently floored/capped at 1–2;
  downloads include automated retrieval (~37% at last audit, cohort split
  unknown); no publish/install timestamps in source files.
- Search panel is ARC-selected (benchmark frozen to prevent goalpost
  movement, but selection bias remains); thin result sets weight
  differently from contested ones — reported separately.
- 133 precedent packages ≠ 133/350 Values without slug→value mapping.
- This draft examines distribution instruments, not the underlying
  research claims; scientific adoption record is a separate instrument.

## 9. New computational properties extracted (candidates, unexamined)

From the examination itself, candidate properties for the record —
**candidates only, none standing until examined**:
1. *Verdict-ceiling property:* an instrument's emitted verdict strength
   must not exceed the evidence class actually inspected; unknown ⇒
   INSUFFICIENT_EVIDENCE, never pass.
2. *Assurance-gap detectability:* assurance-exceeding-evidence is
   machine-detectable from claim language vs check inventory (16/16
   flagged carried it or its promo/unpinned sibling).
3. *Report-channel purity:* verdict output carrying promotional or
   unpinned install content corrupts the evidence channel it reports on.
4. *Counter-band suspicion:* uniform 1–2 install band across 221 listings
   as a telemetry-integrity signal requiring investigation before any
   preference inference.

## 10. What this demonstrates (once §5–§6 close)

ARC discovers a defect in its own instruments, examines it in public,
corrects it, and converts the correction into reusable knowledge — the
cultivator process applied to the institution itself. Until remediation
is live-verified, that sentence is a commitment, not a claim.
