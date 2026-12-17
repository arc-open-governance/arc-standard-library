# Canonical Package Sync — One Science, Five Shelves (2026-12-17)
Directive (Ricky): same canonical packages ship ClawHub, Skills.sh, MCP, GitHub, Wunderland. No divergent scientific versions.

## Divergence audit (verified Seat 2)
- Local pools: 816 unique slugs, 0 duplicate slugs, 0 divergent-hash duplicates across skills/wave2-7/rugpull. Single-source locally is clean.
- ClawHub live: 421 listings (wave rolling, cap 200/day) vs 816 staged — lag is cap, not divergence; submitted != live.
- GitHub arc-standard-library: 199 skills/10 domains live; Skills.sh discovery found 196/199 pre-YAML-fix (3 unquoted-colon descriptions, fix staged/shipped per lane34); re-verify 199/0 owed. Repo description stale "33" — owner ask staged.
- MCP: 12 hosted tools live; instruments via arc_standard_library retrieval, not per-package tools; registry metadata stale 42-skill description, republish at 199 owed.
- Wunderland: marketplace collections staged, listing JSON twin parity not yet hash-verified per slug — unknown=null until sync run.
- Distribution ledger: 608 rows (pre-wave6/7), stdlib slug mapping null — superseded by canonical manifest for slug/hash truth.

## Single-source system staged
- canonical-manifest.json (arc-canonical-manifest/1): 816 packages, per-file SHA-256, canonical_sha256, five channel states. Generator build_canonical_manifest.py, deterministic, duplicate slug = hard fail.
- adapters/ADAPTERS.md: transform-only rules per channel; install-line/frontmatter are the only permitted deltas.
- Release train: factory G8 conformance -> manifest regen -> all five renderings generated -> per-channel readback hash -> drift pauses promotion.
- arc-package/1 declaration travels with every rendering (class, conformance, receipt format, credit).

## GMAP packet
A (recommended): adopt canonical manifest as slug/hash truth; sync GitHub stdlib + Skills.sh re-verify 199/0; MCP registry metadata republish; Wunderland twin hash check; ClawHub continues cap cadence. Receipts per channel.
B: A + automated drift cron (daily hash compare, alert on mismatch).
C: hold staged.
Claims gates: counts dated/recount day-of-publish; downloads=retrieval events; revenue $0; SCREENED ceiling; no channel launders flagged packages.
