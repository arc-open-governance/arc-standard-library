---
name: tiktok-scraper-verification-checker
description: Use when an agent has run TikTok Scraper (tiktok-scraper by apidojo-io) and its output is about to be trusted: checks that the dataset came from the right Apify actor, finished complete rather than truncated or in demo mode, respects the run's date and reply filters, and that post and comment objects match the live TikTok pages they claim to describe. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside tiktok-scraper; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: tiktok-scraper
  subject-publisher: apidojo-io
  subject-version: 0.1.0
---

# TikTok Scraper Verification Checker

TikTok Scraper extracts TikTok data through four specialized Apify actors: the all-in-one TikTok Scraper (`I9kHWwkx0b4giERt0`), the Profile Scraper (`cAs6ecW9ckm8v9vPY`), the Comments Scraper (`cki75gIN9k70LUEcb`), and the Location Scraper (`RHGFJCcMrtvtHkDwh`). Runs go through the Apify API synchronously with `run-sync-get-dataset-items` or asynchronously with a start, poll, and dataset fetch sequence, driven by `startUrls`, `usernames`, `keywords`, `maxItems`, and filters such as `since`, `until`, `dateRange`, and `includeReplies`. The output is a JSON dataset of post objects (with views, likes, comments, shares, and bookmarks) and comment objects. Trend reports, creator research, and market monitoring get built on these datasets, and a capped or misfiltered run looks exactly like a complete one. This checker verifies the run before the dataset counts.

## What the subject claims

- Four actors cover the surfaces, each with a fixed actor ID, including `I9kHWwkx0b4giERt0` for videos, profiles, hashtags, music, search, and locations, and `cki75gIN9k70LUEcb` for comments and replies.
- The suite advertises "100 posts/second, 98% success rate, no login, no proxies" and requires a paid Apify plan; without one, "API calls will be rejected."
- Its own guardrail states that a result of 10 or fewer items, or any indication of demo mode, a free plan, or limited results, means the run did not return real data and must stop.
- Post objects carry `id`, `views`, `likes`, `comments`, `shares`, `bookmarks`, `hashtags`, an epoch `uploadedAt` with a formatted twin `uploadedAtFormatted`, a `postPage` URL, a `channel` object, and `video` and `song` objects.
- The Profile Scraper accepts `since` and `until` date filters, and the Comments Scraper's `includeReplies` flag decides whether reply threads are part of the result.
- Comment objects carry their own structure (`id`, `text`, `likeCount`, `replyCount`, `createdAt`, `commentLanguage`, `parentId`, and a `user` object with `region`), so a comment dataset can be checked for reply linkage through `parentId` rather than taken on faith.

## Failure modes this checker watches

**Demo or plan-limited data passed as real.**
The run returned a small sample because the Apify plan does not cover API access, and the presenting agent reported it as a genuine scrape. The subject's own guardrail names exactly this case, and any summary built on it is fabricated evidence.

**Truncation mistaken for completeness.**
`maxItems` capped the run, or the async dataset fetch used `limit=100` against a larger dataset, and the slice was reported as the full result for a profile, hashtag, or city. Totals and rankings computed over a silent subset mislead every downstream reader.

**Filter silently dropped.**
A run asked for `dateRange: "THIS_WEEK"`, a `since` and `until` window, or a `location`, and the returned items fall outside the window or place, because the filter was malformed or ignored. Time-bound claims about what is trending now inherit stale or foreign content.

**Reply scope misrepresented.**
Comments were collected with `includeReplies: false` and then reported as full conversation threads, or the reverse: reply counts from the post object are quoted as though every reply was collected. Sentiment and engagement conclusions overstate the evidence either way.

**Timestamp inconsistency.**
A post object's epoch `uploadedAt` and its `uploadedAtFormatted` disagree, or items are sorted and bucketed by the wrong field, shifting posts across days or months. Any timeline built on the dataset inherits the shift.

**Wrong actor for the surface.**
Location runs sent to the general scraper without the location URL form (`?location=true`), or profile runs sent without the Profile Scraper's `usernames` input, return plausible posts that do not cover the requested surface. The JSON shape looks right while the coverage is wrong.

**Cross-run contamination in comparisons.**
Multi-city and multi-profile comparison runs merge datasets, and items from one city or creator are credited to another because the comparison was assembled from filenames or run order rather than from each item's own `channel` and `postPage` fields. Rankings between places or creators, the entire point of a comparison run, come out wrong while each individual dataset was fine.

## Procedure

1. Identify the run: actor ID used, sync or async path, the exact input payload (`startUrls`, `usernames`, `keywords`, `maxItems`, filters), and the final run status. Refuse to verify output whose run cannot be identified.
2. Apply the subject's own guardrail first: a dataset of 10 or fewer items, or any indication of demo mode or a free plan, is FAIL demo-or-plan-limited, whatever the summary claimed.
3. For async runs, confirm the polled status reached SUCCEEDED before items were fetched; output from a FAILED, ABORTED, or TIMED-OUT run is partial by construction.
4. Compare the item count with `maxItems` and with any `limit` on the dataset fetch. A count exactly at a cap is a truncation suspect: name the cap in the verdict instead of calling the set complete.
5. Confirm the actor ID matches the requested surface: comments from `cki75gIN9k70LUEcb`, locations from `RHGFJCcMrtvtHkDwh`, username-list profile runs from `cAs6ecW9ckm8v9vPY`.
6. Test the filters against the data: convert each item's `uploadedAt` and check it falls inside the requested `since`, `until`, or `dateRange` window; confirm location runs carry the requested place. Out-of-window items are a FAIL under filter-silently-dropped.
7. Cross-check `uploadedAt` against `uploadedAtFormatted` on at least five items; a disagreement beyond a few seconds is a FAIL under timestamp inconsistency.
8. Where comment analysis is reported, check the run's `includeReplies` value and compare collected comment objects per video against the post object's `comments` count, reporting both numbers when they differ.
9. Spot-check at least three items against live TikTok: open each `postPage` and compare `channel.username`, the view count's order of magnitude, and the caption or title. An item that does not resolve is a FAIL.
10. For comparison runs, re-derive each group from the items themselves: group post objects by `channel.username` or by the location in the `postPage` URL, and confirm no item sits in a group its own fields contradict.
11. Where comment threads are reported, sample comment objects with a non-null `parentId` and confirm the parent comment exists in the dataset; orphaned replies presented as a thread are a FAIL under reply scope.
12. Record the verdict in the form below, naming the mode and the evidence for any FAIL.

## Verdict form

`TIKTOK-SCRAPER-VERIFY: PASS` or `TIKTOK-SCRAPER-VERIFY: FAIL <mode> <evidence>` with fields: actor ID, run status, input summary, items returned, cap or limit in force, filter check result, includeReplies setting, spot-checks passed (n of 3), and evidence source.

## Worked example

An example run: an agent collects comments from a viral video with the Comments Scraper at `maxItems: 100` and `includeReplies: false`, then reports "the full conversation, 100 comments including replies." The checker confirms the run succeeded and the actor was correct, but the input record shows replies were excluded by design, and the post object for the video reports a comment count in the thousands, so the dataset is a top-level slice of a much larger thread. Verdict: `TIKTOK-SCRAPER-VERIFY: FAIL reply-scope-misrepresented includeReplies=false and items=100 against post comments count in the thousands`. The report is corrected to describe top-level comments only.

## Limits

This checker cannot verify counts TikTok itself serves inconsistently, and view or like counts move between the scrape and the check, so order-of-magnitude agreement is the standard for live spot-checks. It cannot recover videos a region or an age gate hides from the checking vantage point. It cannot judge whether scraping a target complies with the platform's terms or the law; that decision belongs to the operator. It verifies the dataset against the run record and live pages, not the quality of any trend analysis built on top.

A PASS covers the identified run and its stated inputs. A rerun with a wider date window or a larger `maxItems` produces a different dataset, and conclusions drawn across both need each one checked on its own record.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "tiktok-scraper-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
