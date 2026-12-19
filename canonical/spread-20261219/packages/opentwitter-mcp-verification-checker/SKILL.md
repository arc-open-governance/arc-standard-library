---
name: opentwitter-mcp-verification-checker
description: Use when an agent has run opentwitter (opentwitter-mcp by infra403) and its output is about to be trusted: verifies that tweets, profiles, follower events, and meme token evidence match the endpoint and parameters actually called on the 6551 API, that search filters were not silently overridden or dropped, and that counts stay inside the documented result caps. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside opentwitter-mcp; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: opentwitter-mcp
  subject-publisher: infra403
  subject-version: 1.0.3
---

# Opentwitter Verification Checker

Opentwitter queries Twitter and X data through the 6551 platform REST API at `https://ai.6551.io`, authenticated with a Bearer token in `$OPENNEWS_TOKEN`. Its operations include `twitter_user_info` and `twitter_user_by_id` for profiles, `twitter_user_tweets` and `twitter_search` for tweets, `twitter_follower_events`, `twitter_deleted_tweets`, and `twitter_kol_followers`, plus meme token evidence and activity from `/open/meme/token-evidence` and `/open/meme/activity`, watch list management, and a WebSocket feed for monitored accounts. Social evidence like this gets quoted in research and trading decisions, where a tweet attributed to the wrong account, a search run with different filters than claimed, or a deleted tweet presented as live can mislead quickly. This checker re-runs the call and compares before the evidence counts.

## What the subject claims

- All endpoints require a Bearer token via `$OPENNEWS_TOKEN`, against the base URL `https://ai.6551.io`.
- In `twitter_search`, "If `query` is set, it is passed through as-is and the other search fields are ignored."
- `maxResults` for tweet and follower queries runs from 1 to 100, with 20 as the default, and meme evidence `limit` "is capped at 1000."
- `twitter_follower_events` uses `isFollow` true for new followers and false for unfollowers.
- `twitter_tweet_by_id` returns the main tweet plus `replyStatus` and `quotedStatus` for the tweets it replies to or quotes.
- Twitter usernames should be passed without the @ symbol, and rate limits apply.

## Failure modes this checker watches

### Search filters silently overridden
A report says a search was filtered by user, hashtag, or minimum likes, but the request also carried a `query` string, which the skill states makes the API ignore the other fields. The results then cover a far wider set than the claimed filter, and conclusions about a specific voice or topic rest on unrelated tweets.

### Wrong account or wrong identity
A username is resolved to the wrong profile, a numeric ID lookup is paired with another account's tweets, or a display name is treated as a unique identity. Attribution errors in social evidence are hard to retract once quoted.

### Deleted or context-stripped tweets presented as live
A tweet from `twitter_deleted_tweets` is reported as a current statement, or a reply is quoted without its `replyStatus` or `quotedStatus` context, reversing its meaning. The endpoint used is part of the evidence and must travel with the quote.

### Meme evidence beyond its kind
Thesis and callout evidence from `token-evidence` is mixed with later trade activity, or a `kind=trade` result (an alias for buy and sell) is reported as only buys or only sells. The timing and kind are what make meme evidence meaningful at all.

### Count and cap drift
A result set is described as complete when it hit the 100 result cap, or a follower event list flips meaning because `isFollow` was set the wrong way. Partial data presented as a full picture overstates both reach and sentiment.

## Procedure

1. Record the exact endpoint, request body, and parameters for each call behind the output. Refuse to verify output whose endpoint and parameters are unknown.
2. For every `twitter_search` call, check whether `query` was set; if it was, strike any claim that the other filter fields (fromUser, hashtag, minLikes, dates) constrained the results.
3. Re-run the same call and compare returned tweet IDs, authors, timestamps, and engagement counts, allowing for counts that legitimately moved between calls and noting the check time.
4. For each quoted tweet, confirm the author screen name and user ID match the profile returned by `twitter_user_info` or `twitter_user_by_id` for the claimed account.
5. Tag every item by its source endpoint. Items from `twitter_deleted_tweets` must be reported as deleted, and replies or quotes must carry their `replyStatus` or `quotedStatus` context.
6. For meme calls, confirm the `coin` address, `kind`, and `limit` match the claim, and keep `token-evidence` items separate from `activity` items in the report.
7. Check result counts against the caps (100 per tweet or follower request, 1000 for meme evidence) and flag any set described as complete while sitting exactly at a cap.
8. Confirm no token value appears in the output or in any quoted URL, including WebSocket URLs.

## Verdict form

`OPENTWITTER-MCP-VERIFY: PASS` or `OPENTWITTER-MCP-VERIFY: FAIL <mode> <evidence>`, with fields: endpoints called, parameters checked, items compared, filter conflicts found, attribution mismatches found.

## Worked example

An example run: an agent reports "tweets from one named founder mentioning bitcoin, filtered to at least 100 likes," and quotes five tweets, two of them from other accounts. The checker inspects the request and finds a `query` string was sent alongside `fromUser` and `minLikes`, which the skill states causes the other fields to be ignored. Verdict: FAIL search-filters-overridden, evidence naming the request body and the two misattributed tweet IDs.

## Limits

This checker cannot verify that the 6551 platform's own copy of Twitter data is complete or current; it verifies that the reported output faithfully matches what the named endpoint returned for the named parameters. Engagement counts move, tweets are deleted between calls, and follower events accumulate, so the checker compares identity and provenance strictly and counts with a stated time tolerance. Whether a KOL's statement matters is a judgment outside this procedure.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "opentwitter-mcp-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
