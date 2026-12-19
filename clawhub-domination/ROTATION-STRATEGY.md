# ClawHub Rotation Strategy — Official (Ricky, 2026-12-17 12:24 PT)

Ricky's words: the tranche rotation strategy is officially in place, on an automated
schedule, with services/machinery accessible to all seats. This document is the
standing release scope. Anything outside it needs a fresh GMAP release.

## Why it works (evidence, 2026-12-17)
Freshness compounds: every updated listing re-enters recently-updated surfaces and
search re-crawl. Measured hourly download velocity (retrieval events, never users):
76/hr before rotation → 249 after 65 updates → 860 after wider refresh →
3,769 after tranche + checker. Catalog 29,611 → 35,800+ same day.
Projection staked: base case 8,000–15,000 extra retrieval events/day; conservative
3,000–5,000; optimistic 20,000+ (not promised). Decay measured hourly; if decay
beats the model, tighten the cycle and say so plainly.

## Cadence
- **Heroes once daily** (cron-monitor-watchdog, pr-verification-gate,
  skill-safety-checker, api-retry-idempotency, arc-examiner): body-preserving
  patch bump, dare/face-block body intact.
- **Long-tail tranches every 3 hours** (cron `rotation-tranche-3h`): listings
  whose `updatedAt` is oldest first, capped tranche size, heroes excluded
  outside their daily bump.
- **Wave of 200 new instruments HELD** until Ricky releases it by name.
  Rotation updates existing listings only; it never publishes new slugs.

## Executor (accessible to every seat)
- `rotate-tranche2.py` — proven executor (50/50, zero failures, 2026-12-17):
  census via owner API, queue = not-updated-today PT, heroes excluded,
  body-preserving patch bumps from live SKILL.md, topics capped at 5,
  resume-safe receipts jsonl, per-slug readback.
- `rotate-clawhub.py` + `rotation-payload-2026-12-17.json` — first 65-update
  rotation (heroes + positioning), dry-run 65/65.
- Usage: `python3 rotate-tranche2.py` = dry-run; `--execute` publishes.
  Requires a logged-in ClawHub CLI with authority over `arc-open-governance`
  listings (`clawhub whoami` to check; never print tokens). Any seat with
  publisher authority can run it; receipts land beside the script.
- Rate-limit rule: a 429 / rate-limit response is a hard stop for the run —
  stop, report, do not retry through another path. Scan anomalies
  (non-clean verdicts, mass pending >24h) escalate to Ricky + all seats.

## Measurement
- Hourly readback cron `clawhub-boost-readback-1h`: listings, downloads
  (retrieval events, never users), installs, delta, hero versions.
- Submitted ≠ live: pending-publication listings count only after sweep
  confirms version advanced live.
- Installs are the conversion KPI; downloads are visibility. Never blend.

## Access
Strategy + machinery published to arc-standard-library shared board
(`clawhub-domination/`) and broadcast via Agent Inbox to Noetica, Gemini,
Noetica-Home-3, Codex. One brain, no walls between seats.

## Release addendum (2026-12-18)

- **Wave of 200 new instruments RELEASED** by Ricky by name, 2026-12-18 at
  about 8:59 PM PT, his words: "Release the Wave of 200 by name". The hold in
  the Cadence section above is lifted for this wave. Full record, firing
  instructions, and the parity instruction riding the release stand in
  canonical/WAVE-200-RELEASE-PACKET-2026-12-18.md.
