---
name: x-scraper-verification-checker
description: Use when an agent has run x-scraper (x-scraper by apidojo-io) and its output is about to be trusted: checks that the returned tweets actually satisfy the run's searchTerms, sort, and language inputs, that retweet and reply flags match the filters requested, and that the dataset is complete rather than capped or demo data. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside x-scraper; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: x-scraper
  subject-publisher: apidojo-io
  subject-version: 1.0.0
---

# X Scraper Verification Checker

x-scraper fetches tweets through a single Apify actor, `nfp1fpt5gUlBwPcor`, driven by Twitter advanced search syntax in the `searchTerms` input: `from:` profile queries, `since:` and `until:` date ranges, `conversation_id:` thread pulls, `list:` queries, `near:` location queries, cashtags, and operators such as `-filter:retweets`, with `sort` (typically "Latest") and an optional `tweetLanguage` filter. Runs go synchronously with `run-sync-get-dataset-items` or asynchronously with a start, poll, and dataset fetch sequence. The document promises the actor fetches exactly what you would see on Twitter search, with no filters or modifications applied, which makes the input query the whole contract: if the returned tweets do not satisfy the query as written, the dataset is wrong no matter how clean the JSON looks. This checker tests the output against the query, item by item.

## What the subject claims

- One actor, `nfp1fpt5gUlBwPcor`, serves every scenario, from profile pulls (`from:NASA`) to conversation threads (`conversation_id:...`) to Twitter Lists (`list:...`).
- Queries use Twitter advanced search syntax in `searchTerms`, including date chunking with paired `since:` and `until:` terms, `-filter:retweets` to exclude retweets, and `near:"San Francisco" within:10mi` for location.
- The actor fetches exactly what you would see on Twitter search, with "no filters or modifications applied."
- Each item is a tweet object with `id`, `url`, `text`, `retweetCount`, `replyCount`, `likeCount`, `quoteCount`, `createdAt`, `lang`, the flags `isReply`, `isRetweet`, and `isQuote`, and an `author` object with `userName`, `followers`, `isVerified`, and `isBlueVerified`.
- The skill requires a paid Apify plan, and its guardrail states that a result of 10 or fewer items, or any indication of demo mode or a free plan, means the run did not return real data.
- The documented date-range pattern splits long ranges into consecutive searchTerms (for example two half-year chunks across a full year), which makes chunk coverage itself part of the contract the output must satisfy.

## Failure modes this checker watches

**Query not honored.**
The searchTerms were malformed, simplified, or silently rewritten before the run, so the dataset answers a broader or different query than the one recorded. A `from:` pull that includes other authors, or a keyword search missing its quoted phrase, produces confident output about the wrong corpus.

**Retweets or replies leaking through filters.**
The query carried `-filter:retweets` yet items arrive with `isRetweet: true`, or a thread pull mixes in unrelated replies. Downstream counts of original posts, and any sentiment read, inherit the contamination.

**Date range gaps.**
Long ranges are supposed to be chunked into paired `since:` and `until:` terms; a missing or overlapping chunk leaves a silent hole or a duplicated band in the timeline. Time series built on the dataset show dips or double counts that look like real events.

**Sort and language drift.**
The run was recorded with `sort: "Latest"` and `tweetLanguage: "en"`, but the items arrive unordered or in other languages, because the parameters were dropped from the actual payload. "Latest" claims and language-based analysis both fail quietly.

**Truncation mistaken for completeness.**
`maxItems` capped the run, or the async fetch used `limit=100` against a larger dataset, and the slice was reported as the full result set for a busy query. For high-volume terms the slice is also the most recent slice, biasing every conclusion toward the present.

**Duplicates across terms.**
A run with several searchTerms (multiple profiles, cashtag alternatives) returns the same tweet under more than one term, and naive aggregation counts it twice. Totals, rankings, and per-author comparisons all inflate.

**Author identity drift.**
Handles change, accounts are renamed, and author objects carry both a stable numeric `id` and a mutable `userName`; a longitudinal dataset assembled by handle alone can silently switch which account it tracks, or merge two accounts that shared a handle at different times. Attribution over time, the usual reason for repeated profile pulls, breaks without any item looking wrong.

## Procedure

1. Identify the run: the exact `searchTerms` array as sent, `sort`, `tweetLanguage`, `maxItems`, sync or async path, and the final run status. Refuse to verify output whose sent query cannot be recovered; the recorded intention is not evidence.
2. Apply the subject's guardrail first: a dataset of 10 or fewer items, or any indication of demo mode or a free plan, is FAIL demo-or-plan-limited, whatever the summary claimed.
3. For async runs, confirm the polled status reached SUCCEEDED before the dataset fetch; output from a FAILED, ABORTED, or TIMED-OUT run is partial by construction.
4. Test every item against the query that should have produced it: `author.userName` matches each `from:` term's account (case-insensitive), `createdAt` falls inside the `since:` and `until:` bounds, `lang` matches `tweetLanguage` where set, and `conversation_id:` pulls share the requested conversation. Any systematic mismatch is a FAIL under query-not-honored.
5. Where `-filter:retweets` was in force, scan the flags: any item with `isRetweet: true` is a FAIL under filter leakage. Where the query asked for originals only, check `isReply` the same way.
6. Check ordering when `sort: "Latest"` was requested: `createdAt` should be non-increasing across the dataset, allowing small ties. A shuffled set means the sort parameter did not govern the output.
7. Deduplicate by tweet `id` and report the duplicate count; if duplicates were included in any reported total, that total is a FAIL until recomputed.
8. Compare the item count with `maxItems` and any fetch `limit`; a count exactly at a cap is a truncation suspect and must be named as a capped slice in the verdict.
9. Spot-check at least three items against live X: open each item's `url` and compare `author.userName`, the text's opening words, and the engagement counts' order of magnitude.
10. For chunked date ranges, lay the chunks end to end and confirm they cover the requested range with no gap longer than the boundary day and no unexplained overlap; report any hole by its dates.
11. Where results are compared across runs or time, confirm author identity by the numeric author `id`, not the handle alone, and flag any dataset where one handle maps to two IDs or one ID to two handles.
12. Record the verdict in the form below, naming the mode and the evidence for any FAIL.

## Verdict form

`X-SCRAPER-VERIFY: PASS` or `X-SCRAPER-VERIFY: FAIL <mode> <evidence>` with fields: searchTerms as sent, sort and language settings, run status, items returned, duplicates found, filter leakage count, cap in force, spot-checks passed (n of 3), and evidence source.

## Worked example

An example run: an agent pulls a week of posts with two chunked terms, `from:ExampleCorp since:2025-01-01 until:2025-01-04` and `from:ExampleCorp since:2025-01-04 until:2025-01-08`, plus `-filter:retweets`, and reports 240 original posts. The checker finds 11 items with `isRetweet: true` despite the filter, and 9 duplicate tweet IDs where the chunks overlap at the boundary day, so the true original count is materially lower. Verdict: `X-SCRAPER-VERIFY: FAIL filter-leakage-and-duplication 11 retweets present under -filter:retweets; 9 duplicate ids across chunk boundary; reported total 240 not recomputed`. The totals are rebuilt from the deduplicated set before anyone cites them.

## Limits

This checker cannot reproduce X's own search index; it verifies that returned items satisfy the query as written, not that X search itself returned everything that exists. Engagement counts move after the scrape, so live spot-checks use order-of-magnitude agreement. It cannot judge whether scraping a given account or term complies with the platform's terms or the law; that decision belongs to the operator. It verifies the dataset, not the quality of any analysis built on it.

A PASS covers the identified run and the searchTerms as sent. Editing a term, widening a date range, or dropping a filter produces a new dataset whose conclusions need their own check, even when the topic looks the same.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "x-scraper-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
