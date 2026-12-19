---
name: goplaces-verification-checker
description: Use when an agent has run Goplaces (goplaces by steipete) and its output is about to be trusted: verifies that search filters were actually applied, that place details and reviews came from the named place_id, that JSON output parses and matches the human output, and that pagination did not silently truncate results. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside goplaces; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: goplaces
  subject-publisher: steipete
  subject-version: 1.0.0
---

# Goplaces Verification Checker

Goplaces is a command line client for the Google Places API (New). It runs `goplaces search` with filters such as `--open-now`, `--min-rating`, `--limit`, `--lat`/`--lng`/`--radius-m`, and `--page-token`, resolves a place name with `goplaces resolve`, and fetches `goplaces details <place_id> --reviews`, emitting human output by default and structured output with `--json`. Place results feed directions, recommendations, and bookings, so a result that quietly ignored a filter or came from the wrong location reads as fact while being wrong. This checker re-examines the command and its output before the places are trusted.

## What the subject claims

- `goplaces search "coffee" --open-now --min-rating 4 --limit 5` returns coffee places that are open now and rated at least 4.
- Location bias is available through `--lat 40.8 --lng -73.9 --radius-m 3000`, and further pages through `--page-token "NEXT_PAGE_TOKEN"`.
- `goplaces resolve "Soho, London" --limit 5` resolves a named area to candidate places, and `goplaces details <place_id> --reviews` returns details and reviews for that place.
- `--json` produces script-ready JSON output of the same results.
- Price levels run 0 to 4, from free to very expensive, and the type filter sends only the first `--type` value because the API accepts one.
- The CLI requires `GOOGLE_PLACES_API_KEY`, with `GOOGLE_PLACES_BASE_URL` available for testing or proxying.

## Failure modes this checker watches

**Filter silently dropped.** The agent asked for `--open-now --min-rating 4` but reports a closed or low rated place because the flags were mistyped, unsupported in that invocation, or never passed. The user acts on a place that fails the very criteria they set.

**Wrong center, wrong city.** A search runs without the intended `--lat`/`--lng` bias, or with coordinates from an earlier query, so results describe a different neighborhood or city with similar place names. Every name looks plausible, which is what makes the error hard to spot.

**Place identity mix-up.** Details or reviews are fetched for a `place_id` from a different result than the one named in the report, a common slip after a resolve step returns several candidates. The address, hours, and reviews then belong to a namesake business.

**Pagination truncation presented as complete.** The first page is returned, a next page token exists, and the agent presents the list as the full set of options. Choices the user never saw are treated as if they did not exist.

**JSON and human output divergence.** The `--json` output a script consumes differs from the human output the agent summarized, through truncation, stale caching, or a parse that dropped fields. Decisions get made from one version while the record holds another.

**Stale or proxied data presented as live.** When `GOOGLE_PLACES_BASE_URL` points at a testing proxy or a cached mirror, results can be fixtures rather than live Places data, yet they are reported as current fact about the real world. Hours and ratings from a test dataset are worse than no answer, because they arrive with the API's authority attached.

## Procedure

1. Recover the exact command the agent ran, including every flag. Compare it against the user's stated criteria: query text, open-now, minimum rating, limit, type, and any location bias.
2. Check each returned place against the filters: rating at or above `--min-rating`, open state consistent with `--open-now` at the time of the search, and price level within any stated range (0 to 4).
3. If a location bias was intended, confirm the `--lat`, `--lng`, and `--radius-m` values on the command match the intended area, and spot check that returned places fall plausibly inside that radius.
4. For any details or reviews quoted, re-run `goplaces details <place_id>` for the exact place_id of the named result and confirm the name, address, and review text match what was reported.
5. If more results may exist, check whether the output carried a next page token. If it did and the agent did not fetch it, mark the list as partial rather than complete.
6. When `--json` output was used downstream, parse it and confirm it contains the same place names, ratings, and place_ids as the summary given to the user. Unparseable JSON is a fail.
7. Confirm only the first `--type` value was relied on, since the subject sends only that one. A report claiming several type filters were applied is a fail.
8. Check whether `GOOGLE_PLACES_BASE_URL` is set in the environment for the run. If it points anywhere other than the production API, the results must be labeled as test or proxy data before they are used.
9. Confirm the API key in use belongs to the intended project when several are present, since quota errors or restricted results from the wrong key can silently shrink a result set.

## Verdict form

`GOPLACES-VERIFY: PASS` or `GOPLACES-VERIFY: FAIL <mode> <evidence>` where mode is one of filter-dropped, wrong-center, identity-mixup, pagination-truncation, output-divergence, and evidence names the command, the place, and the field checked.

## Worked example

An example run: a user asks for coffee near a hotel, open now, rated 4 or better, and the agent recommends a cafe rated 3.6. The checker compares the reported cafe against the recorded command, finds `--min-rating 4` was passed but the recommended place came from an earlier unfiltered search in the same session, and issues `GOPLACES-VERIFY: FAIL filter-dropped recommended cafe rating 3.6 is below the requested min-rating 4 and does not appear in the filtered result set`. The recommendation is withdrawn until it comes from the filtered output.

## Limits

This checker can verify that filters were applied, identities match, and outputs agree. It cannot verify that Google's underlying place data is itself current: hours, ratings, and open states change, and a place can close without the API knowing yet. It also cannot judge whether a place is good, only whether it is the place that was asked for and correctly described. It also cannot detect a place that exists in the API but has permanently closed since the last data refresh; only a call, a visit, or the business's own current listing settles that.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "goplaces-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
