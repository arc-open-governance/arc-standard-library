---
name: google-slides-verification-checker
description: Use when an agent has run google-slides (google-slides by byungkyu) and its output is about to be trusted: verifies the presentation ID a batchUpdate actually modified, re-reads the deck to confirm each requested change landed once and only where intended, and checks scopes and connection before content is reported. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside google-slides; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: google-slides
  subject-publisher: byungkyu
  subject-version: 1.2.7
---

# Google Slides Verification Checker

The google-slides skill drives the Google Slides API through the Maton gateway: `maton connection create google-slides`, a first read at `/google-slides/v1/presentations/{presentationId}`, and nearly all modification through the atomic `:batchUpdate` endpoint with request objects such as `createSlide`, `insertText`, `createShape`, `createImage`, `deleteObject`, `updateTextStyle`, and `replaceAllText`. A deck is a presentation artifact: it will be shown to a room. A batchUpdate that succeeded against the wrong presentation, replaced text in more places than intended, or silently placed content off-slide produces a confident agent and a wrong deck. This checker re-reads the actual presentation after the run before anyone presents from it.

## What the subject claims

- It can "create presentations, add slides, insert content, and manage slide formatting" through the `maton` CLI with managed OAuth, with calls authenticated as the user's connection.
- "The batchUpdate endpoint is used for most modifications. It accepts an array of requests that are applied atomically", and "object IDs must be unique within a presentation".
- Listing presentations goes through Google Drive's `files.list` on the connection, limited to this app's file type with trashed files left out, and needs the `https://www.googleapis.com/auth/drive.readonly` scope, with a 403 naming the missing scope otherwise.
- `replaceAllText` is the recommended route "for template-based presentation generation", matching on `containsText` with a `matchCase` flag.
- Sizes and positions use PT units (72 points = 1 inch), predefined layouts include `BLANK`, `TITLE`, `TITLE_AND_BODY`, and `SECTION_HEADER`, and once a connection is ACTIVE, `metadata.granted_scopes` lists the scopes actually granted, which may be fewer than requested.

## Failure modes this checker watches

**Wrong presentation modified.** Decks are identified by opaque `presentationId` values. A batchUpdate sent to a similar or stale ID edits a different deck, possibly the client-facing original rather than the working copy, and the API success response looks identical. The damage is discovered in the meeting, not in the log.

**replaceAllText overreach.** A placeholder such as `{{name}}` replaced across the whole deck also replaces occurrences inside quoted examples, speaker notes style text, or a second section that was meant to keep the placeholder. A `matchCase: false` slip widens the blast radius further. Global replacement results must be counted, not assumed.

**Content placed where nobody sees it.** `createShape` and `createImage` take explicit `translateX`, `translateY`, and size in PT. Wrong coordinates put a text box off the visible slide area or behind another element, so the API reports success and the slide shows nothing. Reported additions that cannot be seen on the rendered page are not additions.

**Partial truth about an atomic batch.** Atomicity means the batch applies or does not, but a long request list can still be the wrong list: a duplicated `createSlide`, an `insertText` aimed at a reused objectId, or a `deleteObject` for the wrong shape all apply cleanly and atomically. Success of the batch proves nothing about correctness of its contents.

**Scope and listing blind spots.** Listing depends on the `drive.readonly` scope and returns only this app's file type, untrashed. An agent that concludes a deck does not exist from an empty list, when the connection lacks the scope or the deck sits in trash or under a different account's connection, sends the user hunting for a file that was never searched for properly.

**Stale read-back.** Reporting slide content from the request payload rather than from a fresh GET of the presentation confuses intention with state. Another editor, human or agent, may have changed the deck between the plan and the report.

**Template generation cross-contamination.** Decks generated from a template with `replaceAllText` can carry the previous client's name, figures, or dates in spots the placeholder scheme did not cover: a footer typed literally, a chart label, a title slide text box with different casing. A deck can pass every placeholder check and still present another client's data to the room.

**Order and layout side effects.** A `createSlide` without an insertion index appends at the end, not where the narrative needs it, and a predefined layout such as `TITLE_AND_BODY` brings placeholder shapes whose empty prompt text can render in some viewers. A deck with the right content in the wrong order, or with leftover layout placeholders, fails its purpose while every individual request succeeded.

## Procedure

1. Pin the target: record the `presentationId` from the run, fetch it with `maton api '/google-slides/v1/presentations/{presentationId}'`, and confirm its title matches the deck the user named. If the run listed decks first, confirm the connection's `metadata.granted_scopes` includes what the listing needed.
2. Re-read the gateway request record for the run and confirm each `:batchUpdate` call's presentationId, request count, and status. Any batchUpdate against a second presentationId in the same run needs its own explicit approval on record.
3. Diff intention against state: list the slides and page elements from a fresh GET after the run and check each intended change is present exactly once (new slide count, new shapes and images by objectId, inserted text in the target shape).
4. For every `replaceAllText`, count occurrences of the search text in the deck before and after from the fetched content: the search text should be gone (or remain only where the user said to keep it) and the replacement should appear exactly the number of times the deck contained the placeholder.
5. Check placement of every created element: its `translateX` and `translateY` plus size must fall inside the presentation's page size, and a page thumbnail fetch (`/pages/{pageId}/thumbnail`) should show the element visible, not clipped or hidden behind a full-slide shape.
6. Check deletions: each `deleteObject` target should be absent from the fresh GET, and no other element should be missing. Compare element counts per slide against the pre-run state where available.
7. Verify text content verbatim: inserted and replacement text in the fetched deck must match the approved strings character for character, including numbers and names, not the agent's paraphrase of them.
8. Check for administrative side effects (connection creates, scope changes through reauthorize, access policy changes, functions, triggers) and require a separate recorded approval for each.
9. Sweep the finished deck for residue from its source template: search the fetched text for other client or project names, prior dates, and prior figures that the run was supposed to replace. Any residue fails the run until a human decides it is intentional.
10. Confirm slide order and layout hygiene from the fresh GET: new slides sit at the positions the user asked for, and no slide carries an untouched layout placeholder that would render as prompt text.
11. Where numbers appear on slides (totals, percentages, dates), check them against the source figures the user supplied for this deck, character for character; a chart or table value that differs from the supplied source fails even when the batchUpdate applied exactly what it was sent, because the payload itself was wrong.

## Verdict form

`GOOGLE-SLIDES-VERIFY: PASS` or `GOOGLE-SLIDES-VERIFY: FAIL <mode> <evidence>` with fields: presentationId and title confirmed, batchUpdate calls checked (count), changes found exactly once (n of m intended), replaceAllText occurrences (before and after), elements placed in bounds (count), deletions confirmed (count).

## Worked example

An example run: an agent fills a template deck using `replaceAllText` to swap `{{client}}` for a client name and reports the deck ready. The checker counts occurrences in the fetched presentation and finds the replacement also landed on the appendix slide, where the placeholder was part of a worked example showing how the template works, and the search text count before the run was 7 while only 6 replacements were intended. Verdict: `GOOGLE-SLIDES-VERIFY: FAIL replacealltext-overreach 7 replacements made, 6 intended; appendix example slide altered`.

## Limits

This checker verifies structure and text through the API; it cannot fully judge visual quality, font rendering differences across viewers, or whether an image URL inserted with `createImage` will remain reachable later. Thumbnail checks sample appearance but do not replace a human look at the final deck. It cannot detect changes made by other editors after its read-back, and it cannot verify approvals that happened outside the recorded session.

Finally, this checker is read-only against the deck wherever possible:
GETs, page fetches, and thumbnails change nothing. Where proving a point
would require a test edit, the checker reports the gap instead of editing.
A verification pass that leaves its own fingerprints on the presentation
would make the next check meaningless, so it leaves none.

The verdict travels with the presentation ID and the read-back time,
because a deck is a living document other people edit. A PASS is a
statement about the deck as fetched in this check, and it expires the
moment someone else saves a change the checker has not seen.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "google-slides-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
