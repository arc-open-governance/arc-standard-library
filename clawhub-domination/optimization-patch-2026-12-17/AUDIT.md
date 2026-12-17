# ClawHub optimization patch — reconstructed audit 2026-12-17

Seat 2 reconstruction from live data. Original patch disk was not located (inbox demands cursors 1829-1832, zero claims per parent handoff); this package is rebuilt from the live catalog, not recovered bytes. Counts below are actuals from the census, never forced.

## Census
- Owner: arc-open-governance
- Endpoint: GET https://clawhub.ai/api/v1/skills?owner=arc-open-governance&limit=200 with nextCursor pagination (2 pages: 200 + 68)
- Listings audited: 268 unique slugs
- Downloads (retrieval events, never users): 29003; installs: 275

## Findings (listings per issue)
- no_price_language_in_summary: 268
- summary_no_buyer_trigger: 209
- topics_under_3: 190
- no_receipt_language_in_summary: 176
- summary_insider_pos_lead: 128
- title_no_benefit_clause: 102
- category_other: 88
- face_block_not_in_latest_changelog: 88
- generic_title_suffix_no_buyer_benefit: 48

## Patch contents
- positioning-improvements.json: 63 improvements (highest-download listings among 190 needing positioning work; remainder is wave 2 queue, not silently dropped)
- flagships.json: 8 candidates ranked by live downloads/installs, live-listing SHA-256 each, local source hash where a Seat 2 source file exists
- search-gaps.md: 15 gaps from live search probe of 25 buyer queries (15 with no ARC listing in top 20)
- experiment-pairs.json: 30 matched treatment/control pairs, 14-day window

## Discipline
- Downloads are retrieval events, never users. Unknown is null, never zero.
- Claimed never blended with verified. Publication is not claimed here; it requires live listing readback after publish.
- Class A untouched. No emojis.

## Commercial intelligence integration (Ricky, 2026-12-17 06:55 PT)
- Reported scope (kept distinct, never blended): 268 instruments, 29,003 downloads (+29 snapshot), reported installs 275, which matches Seat 2 live census installs sum 275; a separate 209-flat figure exists in another scope — keep scopes distinct, never blend, verify against live API before quoting.
- Search frame: 500-query panel prepared, 50 examined, 13 first-place, 26 top-five, 18 competitor-only, 3 no results (reported). Seat 2 verified live: agent security / skill scanner / skill vetting and safe retry / webhook retry / retry failed task / failure recovery / workflow reliability have no ARC listing in top 20; api-retry-idempotency is #1 for api retry and retry check.
- Priorities: (1) agent security acquisition — Skill Safety Checker substantive improvement, flagship-tier; (2) operational reliability recurring — failure-recovery positioning extension; (3) independent verification monetization.
- Purchasing gap: $19/$49 present (reported); $5 trial and dedicated Retry Check offer unverified — Seat 2 pricing page check 2026-12-17 returned HTTP 302 (not readable anonymously), so offers are NOT claimed live here. Commercial PR #364 open draft offline experiments (reported).
- Seat 2 also checked https://arcopengovernance.org/market live (HTTP 200, 31,814 bytes): no $5/$19/$49 or Retry Check offer text found in returned HTML. Offers remain unverified, not claimed live.
