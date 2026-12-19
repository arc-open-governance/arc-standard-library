---
name: qq-zone-photo-verification-checker
description: Use when an agent has run Qq Zone Photo (qq-zone-photo by wscats) and its output is about to be trusted: checks that a claimed album backup is actually complete on disk, that uploads landed in the intended album, and that downloads are real image files rather than error pages, all against the album listings the tool itself returns. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside qq-zone-photo; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: qq-zone-photo
  subject-publisher: wscats
  subject-version: 1.0.3
---

# QQ Zone Photo Verification Checker

Qq Zone Photo manages QQ Zone albums through a single CLI, `scripts/qzone_photos.py`, run inside the project virtualenv with a `cookies.json` session file. Its actions are `login` (QR code sign-in that saves the cookie), `list` (all albums), `photos` (the photos in one album, by `--album-id`), `upload` (one photo into an album), `download` (one photo by `--url`), `download-album` (a whole album into `--output`), and `create` (a new album by `--title`). The commonest use is backup, and backup is where silent failure hurts most: a run that stops halfway, or saves error pages in place of photos, looks exactly like a completed backup until the day the originals are gone. This checker verifies the local result against the album listings, which are the source of truth the tool itself provides.

## What the subject claims

- All commands run as `python3 scripts/qzone_photos.py --action <ACTION>` with the project `.venv` activated and a valid `cookies.json`; the action table fixes each action's required parameters, such as `--album-id` and `--cookies` for `photos`, and `--photo` for `upload`.
- The cookie file carries `qq_number`, `p_skey`, `skey`, and `uin`, and the security notes state it holds full QQ Zone access, is stored only locally, is never uploaded to any server, and expires, after which a fresh `login` is required.
- `download-album` downloads an entire album to the `--output` directory, and `download` fetches a single photo by URL, so a backup claim is testable: the album's photo list and the files on disk should agree.
- `upload` without `--album-id` is possible per the action table (the parameter is listed as optional), which makes the destination album a thing to verify rather than assume.
- The document is candid that the tool uses an unofficial QQ Zone API and that Tencent interface changes may require adaptation, so action failures after an interface change are an expected hazard, not an anomaly.
- The documented scenarios name the four canonical jobs (back up a named album, upload a named photo to a named album, back up all albums, and create an album then upload several photos into it), so each run's claim can be matched against the scenario it belongs to and the parameters that scenario requires.

## Failure modes this checker watches

**Incomplete backup reported as complete.**
`download-album` stops partway (a network break, an expired cookie mid-run, an interface change) and the agent reports the album backed up based on the files that did arrive. The gap is invisible until someone counts, and by then the user may have deleted the originals.

**Error pages saved as photos.**
An expired or rejected session returns HTML or JSON error content, and the download path saves it under image filenames. The folder fills with files of the right names and the wrong content, a corruption that file counts alone will never reveal.

**Empty result misread as an empty account.**
`list` or `photos` returns nothing because the cookie in `cookies.json` has expired, and the result is reported as "the album is empty" or "there are no albums." A credential failure dressed as a finding can lead a user to believe their photos are gone, or to stop a backup that was never attempted.

**Upload to the wrong album.**
`upload` ran without the intended `--album-id`, or with an ID copied from a different album in the `list` output, and the photo landed in a default or wrong album while the report names the intended one. The user later cannot find the photo where they were told it is.

**Duplicate or overwritten downloads.**
A re-run of `download-album` into the same `--output` overwrites earlier files or mixes two albums' photos under colliding filenames, so the on-disk set no longer corresponds to any single album listing.

**Cookie mishandling.**
`cookies.json` gets copied into the download output, a deliverable folder, or a repository, or its values appear in a log or report. The document itself warns the file carries full account access; wherever it travels, the account travels.

**All-album backup with silent per-album gaps.**
A full backup iterates every album from `list`, and one album's failure (an interface error, a permissions quirk) is absorbed into an overall success report. The user believes the whole account is safe while one album, possibly the one that matters, never came down.

## Procedure

1. Establish the session state first: confirm which `cookies.json` the run used and that it was accepted, by checking that a `list` call in the same session returned the account's albums. If the session was expired, every empty result from the run is a credential failure, not a finding.
2. For a backup claim, get the album's own count: run or read the `photos` listing for the `--album-id` in question and count the entries. Then count the files in the `--output` directory for that album. Any shortfall is a FAIL under incomplete backup, with both numbers stated.
3. Test the downloaded files as images: check a sample (at least five files, or all files if fewer) for nonzero size and image file signatures (JPEG, PNG, or GIF headers) rather than HTML or JSON openings. Any error-content file is a FAIL under error pages saved as photos, and one failure justifies testing the whole set.
4. For an upload claim, re-list the destination album with `photos` and confirm the uploaded photo appears there, and confirm the `--album-id` used matches the album the user named, resolved through the `list` output rather than assumed.
5. For a `create` claim, confirm the new album appears in a fresh `list` with the requested `--title` (and `--desc` where given), and record its album ID from the listing.
6. Check for mixing: confirm the output directory for an album download contains only that album's photos, by comparing filenames or URLs against the single album's `photos` listing.
7. Confirm `cookies.json` exists only at its working location: search the output directory and any deliverable the run produced for the file or for its `p_skey` and `skey` values. Any appearance is a FAIL under cookie mishandling.
8. For an all-album backup, verify per album rather than in aggregate: build the album list from `list`, and produce a count comparison for each album separately, so one failed album cannot hide inside a healthy total.
9. Confirm the run used the documented invocation shape (virtualenv activated, `scripts/qzone_photos.py`, `--cookies` pointing at the intended file); a run improvised around a different cookie file or an unactivated environment is reported as unverified until repeated properly.
10. Record the verdict in the form below, naming the mode and the evidence for any FAIL.

## Verdict form

`QQ-ZONE-PHOTO-VERIFY: PASS` or `QQ-ZONE-PHOTO-VERIFY: FAIL <mode> <evidence>` with fields: action checked, album ID and title, listing count versus on-disk count (for downloads), image signature sample passed (n of n), destination album confirmed (for uploads), cookie contained (yes or no), and evidence source.

## Worked example

An example run: a user asks to back up a travel album, and the agent runs `download-album` and reports all photos saved. The checker pulls the album's `photos` listing, which holds 212 entries, and counts 167 files in the output directory; sampling the files finds three that open with HTML markup instead of a JPEG header, marking where the session faltered mid-run. Verdict: `QQ-ZONE-PHOTO-VERIFY: FAIL incomplete-backup listing count 212 against 167 files on disk, with 3 sampled files holding error content rather than image data`. The session is renewed with `login` and the album is downloaded again before anyone treats the backup as real.

## Limits

This checker verifies against the tool's own listings at check time; photos added to or removed from QQ Zone between the run and the check will show as count differences that are not failures, so counts should be read with the run's timing in mind. It cannot verify photos inside albums the session cannot see, and it cannot restore files a bad run overwrote. Because the underlying API is unofficial, an interface change can make listings themselves unreliable, in which case this checker reports the disagreement rather than guessing which side is right.

A PASS covers the albums and files named in the verdict at check time. It is not a standing guarantee about the account: later uploads, deletions, or a fresh partial run each need their own comparison before anyone calls the backup current.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "qq-zone-photo-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
