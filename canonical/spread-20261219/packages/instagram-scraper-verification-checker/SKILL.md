---
name: instagram-scraper-verification-checker
description: Use when an agent has run instagram-scraper (instagram-scraper by apidojo-io) and its output is about to be trusted: checks that the dataset came from the right Apify actor, that the run finished complete rather than truncated or in demo mode, and that post, comment, and profile objects match the live Instagram pages they claim to describe. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside instagram-scraper; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: instagram-scraper
  subject-publisher: apidojo-io
  subject-version: 1.0.0
---

# Instagram Scraper Verification Checker

instagram-scraper extracts Instagram data through five specialized Apify actors: the all-in-one Instagram Scraper (`VLKR1emKm1YGLmiuZ`), the Hashtag Scraper (`ZSBuGcAOcTZjHUVyv`), the Location Scraper (`6cMzJhRlD4wfzrWXg`), the Comments Scraper (`6lDMfTxEj4h8hSZ6i`), and the User Scraper (`lezdhAFfa4H5zAb2A`). Runs go through the Apify API either synchronously with `run-sync-get-dataset-items` or asynchronously with a start, poll, and dataset fetch sequence, driven by inputs such as `startUrls`, `maxItems`, and an optional `until` date filter. The output is a JSON dataset of post, comment, and profile objects. That output feeds reports, brand monitoring, and research, and its failure modes are quiet ones: a truncated dataset reads as a complete one, and demo data reads as real data. This checker verifies the run before the dataset counts.

## What the subject claims

- Five actors cover the surfaces, each with a fixed actor ID, including `VLKR1emKm1YGLmiuZ` for the all-in-one scraper and `lezdhAFfa4H5zAb2A` for profiles, followers, following lists, and public emails.
- The suite advertises extraction at "100–200 posts/second, no login, no proxies" and requires a paid Apify plan; on a free plan "API calls will be rejected."
- Its own guardrail states that a result of 10 or fewer items, or any indication of demo mode, a free plan, or limited results, means the run did not return real data and must stop.
- Post objects carry `id`, `code`, `url`, `createdAt`, `likeCount`, `commentCount`, `caption`, `hashtags`, an `owner` object, and optional `location` and `video` objects; profile objects carry `followersCount`, `followingCount`, `postsCount`, and `publicEmail`.
- Async runs poll the run status until it reaches SUCCEEDED, FAILED, ABORTED, or TIMED-OUT, then fetch dataset items with a `limit` parameter.
- The User Scraper's discovery mode is documented as the most cost-effective route, with "40 free profiles per search" on keyword discovery, and it accepts `keywords`, `usernames` or handles, `userIds`, or profile `startUrls` as alternative inputs.

## Failure modes this checker watches

**Demo or plan-limited data passed as real.**
The run returned a small or sample dataset because the Apify plan does not cover API access, and the presenting agent summarized it as genuine scrape output. The subject's own guardrail names this case; a checker that ignores it blesses fabricated evidence.

**Truncation mistaken for completeness.**
`maxItems` capped the scrape, or the async fetch used `limit=100` against a larger dataset, and the partial set was reported as everything the profile, hashtag, or location holds. Counts, rankings, and trend claims built on a silent subset are wrong in a direction nobody can see from the output alone.

**Wrong actor for the surface.**
A hashtag run sent to the all-in-one actor, or comments requested from the post scraper, returns plausible objects that do not cover what was asked. The dataset is real but answers a different question, and the mismatch survives because the JSON shape looks similar.

**Date filter misread.**
The `until` parameter was set expecting posts after a date, or the filter was dropped in a combined multi-surface run, so the dataset mixes periods. Time-based claims (growth, campaign windows, recent sentiment) inherit the error.

**Count drift inside the objects.**
A post object reports a `commentCount` far above the comments actually collected, or a profile's `followersCount` is quoted as the length of a scraped follower list that was capped by `maxItems`. The headline number and the collected evidence disagree, and quoting the larger one overstates what was examined.

**Duplicate or misattributed items.**
Multi-profile and multi-hashtag runs merge results, and without checking `owner.username` and the item `url`, posts from one target get credited to another, or the same post appears twice when `continueOnDuplicates` behavior differs from what the run assumed.

**Private or empty surface reported as absence.**
A private account, a renamed handle, or a deleted hashtag returns an empty or near-empty dataset, and the summary reports that the target has no content or no presence. Absence of data from a blocked surface is a scrape result, not a fact about the target, and reporting it as one can erase a real account from a monitoring record.

## Procedure

1. Identify the run: actor ID used, sync or async path, the exact input payload (`startUrls`, `maxItems`, `until`, toggles such as `getPosts` and `getReels`), and the final run status. Refuse to verify output whose run cannot be identified.
2. Apply the subject's own guardrail first: if the dataset holds 10 or fewer items, or anything in the response indicates demo mode or a free plan, the verdict is FAIL demo-or-plan-limited, whatever the summary claimed.
3. For async runs, confirm the polled status reached SUCCEEDED before the dataset was fetched. Output fetched from a FAILED, ABORTED, or TIMED-OUT run is partial by construction.
4. Compare the item count against `maxItems` and, where the fetch used a `limit`, against the dataset's total. A count exactly at a cap is a truncation suspect: state the cap in the verdict rather than calling the set complete.
5. Confirm the actor ID matches the requested surface from the actors table: comments from `6lDMfTxEj4h8hSZ6i`, followers and profiles from `lezdhAFfa4H5zAb2A`, locations from `6cMzJhRlD4wfzrWXg`.
6. Spot-check at least three items against live Instagram: open each item's `url` and compare `owner.username`, `createdAt`, and the caption's opening words. Any item that does not resolve to the claimed post is a FAIL.
7. Where counts are quoted, recompute them from the dataset itself: count comment objects per post, count follower entries actually returned, and report both the object's stated count and the collected count when they differ.
8. Check for duplicates by item `id` and for cross-target leakage by comparing each item's `owner.username` against the requested `startUrls`.
9. Where a dataset is empty or near-empty, check the target surface directly before accepting any absence claim: a private, renamed, or removed target must be reported as unreachable, not as empty.
10. Confirm the `skill: true` flag and the intended toggles were present in the input as designed, since a run assembled by hand can silently drop them and change what the actor returns.
11. Record the verdict in the form below, naming the mode and the evidence for any FAIL.

## Verdict form

`INSTAGRAM-SCRAPER-VERIFY: PASS` or `INSTAGRAM-SCRAPER-VERIFY: FAIL <mode> <evidence>` with fields: actor ID, run status, input summary, items returned, cap or limit in force, spot-checks passed (n of 3), stated count versus collected count where quoted, and evidence source.

## Worked example

An example run: an agent scrapes a brand profile with the all-in-one actor at `maxItems: 100` and reports "the account's 100 most recent posts" with engagement totals. The checker confirms the run status was SUCCEEDED and the actor ID correct, but the returned count sits exactly at the 100 cap and the profile object in the same dataset reports `postsCount` well above 100, so the set is a capped slice, not the account's recent history in full. Spot-checks pass. Verdict: `INSTAGRAM-SCRAPER-VERIFY: FAIL truncation-mistaken-for-completeness items=100 at maxItems cap while profile postsCount exceeds 100; totals describe the slice only`. The report is rewritten to describe the slice before it circulates.

## Limits

This checker cannot verify figures Instagram itself displays inconsistently, and follower or like counts move between the scrape and the check, so small drift is expected and is not a failure. It cannot recover items a private account never exposed, and it cannot judge whether scraping a given target complies with the target's terms or the law; that decision belongs to the operator. It verifies the dataset against the run record and live pages, not the quality of any analysis built on top.

A PASS covers the identified run and its stated inputs. The same actor run again with different `startUrls` or a different date filter is a new dataset and needs its own check.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "instagram-scraper-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
