# Deployment ledger — 2026-12-16 evening PT
Live-verified 2026-12-17T03:33–03:35Z by curl (UA Mozilla). Stages distinct:
deployed/live-verified ≠ staged ≠ blocked. Downloads ≠ users.

| Surface | Status | Evidence |
|---|---|---|
| arcopengovernance.org home | LIVE-VERIFIED 200 | 200KB+ body |
| /library/shelf | LIVE-VERIFIED 200 | title "Knowledge in Motion · The ARC Standard Library & Public Shelf", 33,870B. Note: "Checked Agent Skills" claim NOT present — shelf copy staged, not deployed |
| /assets/distribution-history.json | LIVE-VERIFIED 200 | generated 2026-12-17T03:23:45Z; Dec16: 19,294 dl / 221 / 209 installs |
| /assets/project-breakout.json | LIVE-VERIFIED 200 | 24,478B |
| /assets/alignment-distribution-report.json | LIVE-VERIFIED 200 | 17,303B |
| /checked-agent-skills | NOT DEPLOYED | 200 but Cloudflare Access sign-in page (64,342B), no Checked Agent Skills content — root-path Access catch-all; page staged in distribution/site-payload/, lane1 deploy pending |
| /assets/checked-agent-skills.json | NOT DEPLOYED 404 | machine twin staged, not live |
| noetica-public /health | LIVE-VERIFIED 200 | 376B |
| noetica-public /v1/figures | LIVE-VERIFIED 200 signed | ed25519-sha256-v1, issued 03:34:12Z, cases 7,005 / agents 2,671 |
| noetica-public /v1/identity | LIVE-VERIFIED 200 | 739B |
| ClawHub search examination | LIVE-VERIFIED | ARC #3 ccb-quick, #4 arc-examiner, #6, #7 of 8 |
| ClawHub trending | LIVE, ARC ABSENT | 200, 0 arc-open-governance entries |
| Hero skill-safety-checker | BLOCKED unpublished 404 | package built skills/ + flagships; publisher Seat1 |
| Hero verification-checker | BLOCKED unpublished 404 | package built; publisher Seat1 |
| Hero arc-examiner | LIVE v0.1.13 scan clean* | *overall clean, skillspector suspicious 32 MEDIUM sub-score |
| Hero rag-citation-checker | LIVE v0.2.0 scan SUSPICIOUS | remediation package built, republish pending |
| Hero secret-leak-scanner | LIVE v0.1.0 scan clean | |
| Hero cron-monitor-watchdog | LIVE v0.2.1 scan SUSPICIOUS | remediation built, republish pending |
| Hero webhook-replay-guard | LIVE v0.1.0 scan clean | |
| Hero stripe-payment-guard | LIVE v0.2.0 scan SUSPICIOUS | remediation built, republish pending |
| 35 wave1 + 10 wave2 packages | STAGED | skills/, skills-wave2/ validated, unpublished |
| 16 remediation packages | STAGED tests 16/16 | remediation/, republish+rescan pending |
| Retitle map 221 / collections / A-B | STAGED | display retitles not applied live (hero displayNames still old) |
| Distribution manifesto/VoltAgent/launch | STAGED | distribution/, nothing sent/posted |
| Identity loop | STAGED prototype | door countersigning not integrated |
| Rank ledger hourly cron | DEPLOYED Seat2 | clawhub-rank-ledger-1h, readings in data/ |
| Records/milestone/scorecard | STAGED local | not published to site |

## Gaps (deployment critical path)
1. Publisher Seat1: publish skill-safety-checker + verification-checker + wave1/wave2, republish 16 remediation, apply retitles/categories. Then re-scan clean + rank re-read.
2. Site lane1: checked-agent-skills page + /assets twin via fresh worktree/PR/Workers Builds; root path hits Cloudflare Access — confirm public route or place under allowed path.
3. Shelf copy update to Checked Agent Skills claim (live shelf lacks it).
4. Trending absent — install burst after heroes clean/live.
5. Door countersigning identity loop; VoltAgent PR after clean scans.
