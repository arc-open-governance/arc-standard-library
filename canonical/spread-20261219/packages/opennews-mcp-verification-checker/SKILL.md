---
name: opennews-mcp-verification-checker
description: Use when an agent has run opennews (opennews-mcp by infra403) and its output is about to be trusted: verifies that reported articles and signals match the news_search parameters actually sent to the 6551 API, that AI scores and signals are only claimed where the rating finished, and that free endpoint results are not presented as full authenticated coverage. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside opennews-mcp; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: opennews-mcp
  subject-publisher: infra403
  subject-version: 1.0.1
---

# Opennews Verification Checker

Opennews aggregates financial market news through the 6551 API at `https://ai.6551.io`, claiming 85+ sources across 6 engine categories (news, listing, onchain, meme, market, and prediction), each item AI analyzed with an impact score, a trading signal, and bilingual summaries. Its main operation is `POST /open/news_search` with parameters including `q`, `coins`, `engineTypes`, `hasCoin`, `score`, `limit`, and `page`; it also offers a source tree at `/open/news_type`, strategy list and hits endpoints that each consume quota, a WebSocket feed, and free no-token endpoints such as `free_categories` and `free_hot`. News with scores and signals attached invites fast action, so a search run with different filters than reported, or a score quoted before the AI rating finished, turns curation into false confidence. This checker re-runs the search and inspects the raw items before a story counts.

## What the subject claims

- The aggregator covers "85+ data sources" across 6 categories, with 55 news sources, 9 listing exchanges, 2 onchain trackers, 1 meme source, 6 market signals, and 12 prediction signals.
- `POST /open/news_search` is "the primary search endpoint," with `limit` and `page` required and results capped at 100 per request.
- News items carry an AI impact score (the `score` filter runs 0 to 100), trading signals, and summaries in two languages.
- "AI ratings may not be available on all articles (check `status == \"done\"`)," so a rating exists only where that status holds.
- Free endpoints work without a token but are "limited to curated hot news," and free data "is cached and updated periodically," returning 503 while new data is being generated.
- Strategy endpoints query the authenticated user's own strategies, and "each call consumes 1 quota."

## Failure modes this checker watches

### Filter drift between search and story
The report says the news was filtered to named sources, a coin, or a minimum score, but the `engineTypes`, `coins`, or `score` parameters actually sent were broader or different. The reader believes a Bloomberg and Reuters sweep happened when the result came from the whole firehose.

### Score or signal quoted before rating finished
An article whose `aiRating` status is not `done` is reported with an impact score, a grade, or a bullish or bearish signal anyway, filled in from the headline's tone. The skill's own note makes the status the gate, and ignoring it fabricates the most decision heavy field in the item.

### Free results presented as full coverage
A `free_hot` result, cached and curated, is described as a real time search across all 85+ sources. The free tier's limits are the story's limits, and hiding them overstates both freshness and breadth.

### Timestamp and duplication errors
The same story arrives from several sources or in both languages and is counted as several independent confirmations, or a cached item's original publication time is replaced by the fetch time. Apparent consensus and apparent freshness are both artifacts.

### Strategy hits attributed to the market
Hits from `strategy_hits` reflect one user's own strategy configuration, yet they are reported as platform wide signals. A personal filter's output becomes public evidence, and its quota cost is spent without being recorded.

## Procedure

1. Record the exact endpoint and request body for each call behind the output, including `q`, `coins`, `engineTypes`, `hasCoin`, `score`, `limit`, and `page`, and whether the call was authenticated or free. Refuse to verify output whose parameters are unknown.
2. Re-run the same `news_search` call and compare returned item IDs, titles, sources, links, coins, and publication times against the report.
3. For every item reported with a score, grade, or signal, inspect its raw payload and confirm the AI rating status is `done`; list any scored item whose status is anything else.
4. Check the source of each item against the claimed source filter, and confirm the source exists in the `/open/news_type` tree under the claimed category.
5. Deduplicate: group items by link and by title across languages, and flag any place the report counts duplicates as independent stories.
6. If free endpoints were used, confirm the report says so, and check publication times against fetch time so cached items are not described as breaking.
7. For strategy output, confirm the strategy ID and owner context are stated, and count the quota consuming calls made.
8. Confirm no token value appears in the output, including in any quoted WebSocket URL.

## Verdict form

`OPENNEWS-MCP-VERIFY: PASS` or `OPENNEWS-MCP-VERIFY: FAIL <mode> <evidence>`, with fields: endpoints and parameters checked, items compared, items scored without a finished rating, duplicates counted, free versus authenticated calls.

## Worked example

An example run: an agent reports "high impact BTC news, score at least 80, from Bloomberg and Reuters," listing six stories, three of which carry scores even though their rating status is still pending, and two of which are the same story in English and Chinese summaries. The checker re-runs `news_search`, finds no `score` or `engineTypes` filter was sent, and inspects the raw items. Verdict: FAIL score-before-rating-done, evidence naming the unfiltered request body, the pending items, and the duplicated pair.

## Limits

This checker verifies the report against what the 6551 API returned for the stated parameters; it cannot verify the underlying journalism, the quality of the AI scoring model, or whether a signal predicts anything. News moves fast, so a re-run can legitimately return newer items, and the checker compares the reported items rather than demanding an identical feed. It cannot see searches run outside the record it is handed.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "opennews-mcp-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
