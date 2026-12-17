# Census Generation 2 — Lane B (Seat 2 execution, Ricky release 2026-12-16 18:27 PT)

## What exists here (built + verified 2026-12-16 evening PT)
- `census.py` — stdlib-only collector. Fetches distribution-history.json,
  project-breakout.json, alignment-distribution-report.json, signed figures;
  emits `census.json` (schema `arc-census-gen2/1`): twelve institutional
  accounts (Reach, Distribution, Provisioning, Population, Participation,
  Contribution, Adoption, Knowledge, Computation, Production, Economy,
  Influence), 60 figures, each with source, unit, as_of, evidence grade
  (Observed/Verified/Derived/Estimated/Unknown), previous where known.
  Unknown = null, never zero. Downloads = contribution events, never users.
  Per-domain telemetry included; per-skill counters are null/Unknown until
  upstream publishes them (aggregates only today).
- `brief.py` — daily conversion brief vs Dec 16 baseline (dl 19,189,
  installs 209, cum 1.09%, marginal 1.19%, door actors 13, checks 28,
  exam calls 306, filings 2, revenue $0): marginal install rate, funnel
  stage rates, bottleneck movement. Emits `brief-<UTCdate>.md` + `brief.json`.
- `data/` — cached source snapshots (collector refreshes on each run;
  `--offline` reuses cache). Note: figures endpoint truncates for urllib;
  collector retries then falls back to curl.

First verified run (2026-12-17T02:28Z): downloads 19,294 (+105 vs baseline),
installs 209, cumulative install rate 1.083%, marginal 1.18%, funnel
badge->check 11.07%, free->paid 0%, examination->filing 0.654%,
checks/actor 2.15, installs->door actors unknown (identity break intact).
Examination domain still top pull: 99.7 dl/listing.

## Hourly wiring (Gemini / cloud ritual — proposed, not yet deployed)
arc-feed-sync already publishes hourly direct to main. Add one step after
the distribution sync:
```
python3 census.py --out census.json && python3 brief.py
# publish census.json -> www/assets/census-gen2.json
# publish brief.json  -> www/assets/conversion-brief.json
```
Seat 2 fallback: run under existing register-walk-6h / figures-push-6h
cadence until cloud step lands. No credentials needed (public sources only).

## Site publication proposal (GMAP — needs release to push)
- New public JSON surface: `/assets/census-gen2.json` (under /assets per
  Cloudflare Access root rule) + `/assets/conversion-brief.json`.
- PR to Syzygy-research/recursive-settlement: add `tools/build-census-gen2.py`
  (this collector, vendored), generated JSON under `www/assets/`, atlas/RSS
  builders if pages added, guards before push (build-chat-bundles --check,
  check-static-only, test-no-browser-speech, check-products-markets),
  label shell-approved, verify live edge SHA-256 after Workers Builds.
- Optional page: /census rendering the twelve accounts with evidence grades.

## Exact next step
Ricky/Gemini: confirm cloud-ritual owner for the hourly step; then one
released PR publishes the two JSON surfaces. Until then Seat 2 runs the
collector on its 6h cadence and briefs movement in chat.
