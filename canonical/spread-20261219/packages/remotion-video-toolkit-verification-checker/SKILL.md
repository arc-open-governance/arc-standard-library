---
name: remotion-video-toolkit-verification-checker
description: Use when an agent has run Remotion Video Toolkit (remotion-video-toolkit by shreefentsar) and its output is about to be trusted: verifies that the rendered MP4 matches the composition, props, duration, and dimensions that were requested, and that captions and media in the render match their sources. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside remotion-video-toolkit; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: remotion-video-toolkit
  subject-publisher: shreefentsar
  subject-version: 1.4.0
---

# Remotion Video Toolkit Verification Checker

Remotion Video Toolkit teaches an agent to build programmatic video with Remotion and React: compositions defined in code, scenes sequenced and transitioned, captions transcribed and displayed, and a final render through `npx remotion render src/index.ts MyComposition out/video.mp4`, with dynamic data passed as JSON through `--props`. A render that completes is not a render that is right. The wrong composition, stale props, a duration set by calculate-metadata that nobody checked, or captions that drift from the audio all produce a polished MP4 carrying the wrong content. This checker compares the finished file against what was actually requested.

The checker works from the render command, the props payload, the render log, and the output file itself.
It trusts probes and extracted frames over the render's own success message.
A render that cannot produce its command and props for inspection is treated as unverified, not as passed.

## What the subject claims

- The toolkit covers 29 rules across compositions, rendering, animation, timing, sequencing, transitions, media, captions, charts, 3D, and utilities.
- Rendering routes include the CLI, the Node.js API, AWS Lambda, and Cloud Run, with FFmpeg shipping inside `@remotion/renderer`.
- Dynamic data enters through `--props` as JSON, so one template renders a unique video per data set.
- Captions can be transcribed through Whisper, Deepgram, or AssemblyAI, imported from `.srt` files, and displayed with TikTok-style word-by-word highlighting.
- Requirements are Node.js 18+ and React 18+, with projects scaffolded by `npx create-video@latest`.

## Failure modes this checker watches

**Wrong composition or stale props rendered.** The render command names a composition ID and a props payload. Rendering a sibling composition, or reusing a previous run's props file, yields a valid MP4 of the wrong video, and nothing in the file itself announces the swap.

**Duration and dimension mismatch.** Calculate-metadata can set duration, dimensions, and props at render time. If the output's actual length or resolution differs from what the requester specified, the video fails its slot (a social format, an ad placement, a timed segment) while looking finished.

**Caption drift.** Transcribed captions and word-by-word highlighting depend on timing alignment with the audio track. Captions that lag, run ahead, or transcribe a different audio mix than the one embedded make the video misquote its own soundtrack.

**Missing or undecoded media.** The toolkit has a decode check rule because browsers cannot decode every codec. An asset that failed to load or decode can render as a blank stretch or a frozen frame, and a render log that scrolled past is the only trace.

**Text overflow and unreadable type.** Measuring-text and measuring-dom rules exist because rendered text can overflow its container at final dimensions. A preview at one size can hide overflow that appears at the exported resolution.

**Silent partial render.** A Lambda or Cloud Run render can return a file from an interrupted or retried job. A truncated tail, a missing final scene, or audio that ends early will not be caught by file existence alone.

## Procedure

1. Recover the render command or API call. Record the composition ID, the entry point, the output path, and the exact `--props` payload used.
2. Probe the output file with the toolkit's own utilities or ffprobe: duration, width, height, frame rate, and audio presence. Compare each against the requested specification.
3. Confirm the composition rendered is the composition requested, by matching the composition ID in the command against the project registration and by viewing the first, middle, and last frames.
4. Extract frames at several timestamps, including scene transitions and the final second. Check for blank stretches, frozen frames, missing assets, and text overflow at full resolution.
5. If captions are present, compare at least three caption segments against the audio at those timestamps, and check the highlighted word timing on one fast segment.
6. If the video is data-driven, pick two values visible in the render (a name, a price, a statistic) and trace them back to the props payload. Any value not in the payload fails the run.
7. Read the render log for decode warnings, missing asset errors, or retry notices. An unexplained warning on a delivered file fails the run until it is accounted for.
8. Play the audio track through once at the joins between scenes. A transition that clips a word or drops a beat is a defect even when every sampled frame looks right.
9. If the render ran on Lambda or Cloud Run, confirm the returned file came from the final completed job for this request, not from an earlier attempt with older props.
10. Check the file name and output path against the delivery instruction, so the verified file is the file that actually ships.
11. For a batch of personalized renders, run steps 3 and 6 on at least two outputs from different points in the batch, since props errors cluster at file-handling boundaries.

## Verdict form

`REMOTION-VIDEO-TOOLKIT-VERIFY: PASS` or `REMOTION-VIDEO-TOOLKIT-VERIFY: FAIL <mode> <evidence>`, with fields: composition ID, props hash or summary, output duration, output dimensions, frames inspected, captions checked, values traced.

## Worked example

An example run renders a personalized summary video for a customer, passing the customer's name and annual total as props.
The MP4 arrives at the right length and resolution.
The checker traces the two visible values back to the props payload.
The total matches, but the name on screen belongs to the previous customer in the batch, because the props file was reused.
The verdict is FAIL stale-props, with the mismatched name as evidence.
The batch is held until each render's props are re-traced against its own payload.

## Limits

This checker verifies the rendered file against the request and the props; it does not judge creative quality, pacing, or taste.
It samples frames and captions rather than watching every frame, so a brief glitch between sampled timestamps can pass unseen.
It cannot verify rights or licensing for media assets used inside a composition.
It also cannot certify how a platform will re-encode the file on upload; that check belongs after delivery, on the served copy.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "remotion-video-toolkit-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
