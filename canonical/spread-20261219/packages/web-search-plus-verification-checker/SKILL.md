---
name: web-search-plus-verification-checker
description: Use when an agent has run web-search-plus (web-search-plus by robbyczgw-cla) and its output is about to be trusted: verifies which provider actually served the results, whether routing and freshness claims match the metadata, whether extracted text matches the source page, and whether cached or private-URL results were presented as live public evidence. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside web-search-plus; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: web-search-plus
  subject-publisher: robbyczgw-cla
  subject-version: 5.0.1
---

# Web Search Plus Verification Checker

Web Search Plus routes one search command across 11 providers, including Brave, Serper, Exa, Tavily, and SearXNG, choosing by query type (Exa for academic and docs, Serper for security and shopping, Brave for everything else) and falling back when a provider fails, is slow, or returns nothing. Its companion `scripts/extract.py` pulls page text from URLs through seven extraction providers, and results are cached locally by default. The output is source-only: ranked links and extracted page text, not model-written answers. Because routing, fallback, and caching all happen invisibly, an agent can easily misreport which provider answered, how fresh the results are, or whether an answer came from cache. This checker reads the routing metadata and the sources themselves before the results are relied on.

## What the subject claims

- Automatic routing assigns each query one of eight types and picks the first provider: Exa for academic and docs, Serper for security and shopping, Brave for general, news, local, and community queries, with fallback following `auto_routing.provider_priority`.
- The skill is source-only: "ranked links and extracted page text, not model-written answers."
- Freshness and search-type filters are honestly reported: providers without native support report `freshness.applied=false` or `search_type.applied=false` in metadata.
- Local caching is on by default, with cached answers kept up to 7 days for long extracted pages, bypassable per call with `--no-cache`; API keys are never logged or cached.
- Extraction blocks private, loopback, and link-local targets and cloud metadata endpoints by default, and each URL in a batch gets its own result or its own `error` entry.
- Only one provider key or a `SEARXNG_INSTANCE_URL` is needed, and `--explain-routing` shows the routing decision without searching.

## Failure modes this checker watches

**Provider misattribution.** The summary credits Brave or Google-style results while fallback actually served the query from a different provider with a different index and ranking. Source quality judgments built on the wrong provider's reputation mislead every downstream decision.

**Freshness claimed but not applied.** A query ran with `--freshness week`, the serving provider had no native date filter, and the metadata says `freshness.applied=false`, yet the agent presents the results as this week's news. Old pages acquire a false currency.

**Cache presented as live.** The answer came from the local cache, possibly days old for an extracted page, and is reported as a fresh search. Prices, availability, and fast-moving facts are then quoted from a snapshot nobody dated.

**Extraction drift.** Extracted text is truncated to the head and tail window, or spans were selected by query ranking, and the agent quotes it as the page's full content or misses a correction, price change, or disclaimer in the omitted middle. The footer naming the real page length is ignored.

**Sensitive query spread.** A sensitive query was auto-routed and then fell back across several providers, so the query text went to third parties the user never chose, when an explicit `--provider` choice would have contained it. The privacy cost is invisible in the result itself.

**Private URL leakage.** An internal or private URL was extracted after `--allow-private-urls` or `WSP_ALLOW_PRIVATE_URLS=1` was set, and its content is quoted onward as if it were public evidence. Internal material escapes under a public citation.

**Merged research results blurring provenance.** In research mode, results from up to three providers are merged by rank and a page found by several providers ranks higher. An agent can read that merged rank as independent corroboration when the providers share upstream indexes, or quote a query-ranked passage as the source's own emphasis. Agreement manufactured by the merge is presented as agreement in the world.

## Procedure

1. Read the result metadata for the serving provider, the routing type, and any fallback that occurred. Run `python3 scripts/search.py --explain-routing -q "<query>"` and confirm the explained route matches the route reported.
2. Check `freshness.applied` and `search_type.applied` in the metadata whenever a freshness window or news vertical was requested. If either is false, the results must be described as unfiltered; any claim of recency is a fail.
3. Determine whether the answer came from cache. If the claim being made needs live data, re-run with `--no-cache` and compare; a material difference between cached and fresh results must be reported, not silently replaced.
4. For each extracted page relied on, open the source URL directly and compare the quoted passage against the live page. Check the extraction footer for the real page length and any full-text file reference; a quote from beyond the returned window needs the full text, not the window.
5. Confirm result counts and ranking: counts are clamped to 1 to 20, mirror and spam domains are removed, and one domain fills at most two of the top results unless explicit domain filters bypassed those rules. A top set violating this without a stated bypass is suspect.
6. For sensitive queries, list every provider the query was sent to, including fallback hops, from the routing record. If the user named a provider, confirm `--provider` was used and that fallback stayed off unless `--allow-fallback` was approved.
7. Refuse to treat any extraction of a private, loopback, or metadata address as public evidence, and check whether `WSP_ALLOW_PRIVATE_URLS` or `--allow-private-urls` was in play for the run.
8. In research mode output, check the `providers` list on each top result the agent relies on and state which providers actually found it. Treat a page found by one provider as single-sourced regardless of its merged rank.
9. Run `python3 scripts/search.py doctor` when results look anomalous, and confirm the configuration it reports matches the keys and providers the agent believes were available during the run.

## Verdict form

`WEB-SEARCH-PLUS-VERIFY: PASS` or `WEB-SEARCH-PLUS-VERIFY: FAIL <mode> <evidence>` where mode is one of provider-misattribution, freshness-not-applied, cache-as-live, extraction-drift, query-spread, private-url-leakage, and evidence names the provider, metadata field, or URL checked.

## Worked example

An example run: an agent searches for a regulation update with `--freshness week` and reports three developments from the past week. The checker reads the metadata, finds the serving provider reported `freshness.applied=false`, and opens the top result to find it is an 11 month old explainer. The verdict is `WEB-SEARCH-PLUS-VERIFY: FAIL freshness-not-applied metadata reports freshness.applied=false and the top result predates the requested window`. The findings are re-presented as background, not as this week's news.

## Limits

This checker can verify routing, metadata honesty, cache status, and whether extracted text matches the live page at check time. It cannot verify that a source itself is truthful, only that it was found and quoted faithfully. It also cannot reconstruct which providers received a query if the local routing receipts were wiped, and it cannot undo a sensitive query already sent to third parties. It cannot recover the state of a page at the moment it was extracted if the page has changed since; the cached full text under the cache directory is the only record of that earlier state, and it is kept for at most 7 days.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "web-search-plus-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
