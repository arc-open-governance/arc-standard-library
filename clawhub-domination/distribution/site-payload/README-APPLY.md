# Site Payload — Branch-Ready, NOT Pushed
Prepared 2026-12-16 evening PT, Seat 2. Released scope: Ricky "get it all done".
**Not pushed/merged by this lane.** Repo state checked 2026-12-17T02:38Z:
- `~/workspace/mig-site`: clean working tree but detached HEAD at
  456b0f6d (2026-12-10, PR #1123) — stale vs Dec 16 main; unsafe base.
- `~/workspace/recursive-settlement-baseline`: dirty (4 modified files),
  branch ahead 1 / behind 89 vs origin/main — unsafe.
Executor: fresh clone/worktree from current origin/main, isolated branch,
apply files below, run local guards (build-chat-bundles --check,
check-static-only, test-no-browser-speech, check-products-markets;
build-site-atlas if adding page/anchors), PR `--label shell-approved`,
gate on Workers Builds success, verify live edge SHA-256. Class A files
(arc-bundle-1.json, arc-release.json, sw.js) untouched. Public data under
/assets/* per Cloudflare Access root rule.

## Files → destination
- `checked-agent-skills.html` → `www/checked-agent-skills.html`
  (new public page; add to site atlas/nav per current convention;
  plain speech, no browser TTS, Phase 0 disclosure footer retained)
- `checked-agent-skills.json` → `www/assets/checked-agent-skills.json`
  (machine-readable twin: claim, heroes, collections, tier ladder)
- Shelf header copy → existing `/library/shelf` surface: replace header
  with shelf-copy.md primary claim verbatim; hero order + collections
  per shelf-copy.md. Do not create duplicate shelf.
- Manifesto long copy → desk post / shelf page body (manifesto.md).

## Verification before merge
Live numbers re-read at apply time (record/register/values/installs);
tier badges = evidence only; install one-liners tested logged-in;
ClawScan status per hero read live; no downloads-as-users anywhere.
