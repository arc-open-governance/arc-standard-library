---
name: edge-tts-verification-checker
description: Use when an agent has run Edge TTS (edge-tts by i3130002) and its output is about to be trusted: verifies that the delivered audio file was generated from the exact intended text, with the requested voice, rate, and pitch, that trigger words were stripped before synthesis, and that any subtitle file matches the audio it ships with. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside edge-tts; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: edge-tts
  subject-publisher: i3130002
  subject-version: 2.0.0
---

# Edge TTS Verification Checker

Edge TTS converts text to speech through Microsoft Edge's neural TTS service, using either the built-in `tts` tool for simple requests or the bundled `scripts/tts-converter.js` for control over voice, rate, pitch, volume, and format, with `scripts/config-manager.js` holding persistent preferences in `~/.tts-config.json`. It can also save word timed subtitles as JSON with `--save-subtitles`. Audio is easy to trust and hard to proofread: a listener hears a confident voice and rarely checks whether a sentence was dropped, the wrong voice was used, or the file delivered is the file that was generated. This checker compares the text, the settings, and the delivered file before the audio counts as the message.

## What the subject claims

- `node tts-converter.js "Your text"` accepts `--voice`, `--rate`, `--pitch`, `--volume`, `--format`, `--output`, and `--save-subtitles` options, with subtitle output as a JSON file.
- "The skill automatically filters out TTS-related keywords (tts, TTS, text-to-speech) from text before conversion" so trigger words are not spoken.
- Persistent preferences are managed by `config-manager.js` (`--set-voice`, `--set-rate`, `--get`, `--reset`) and stored in `~/.tts-config.json`.
- By default audio lands in the system temporary directory (`/tmp/edge-tts-temp/` on Unix) with unique filenames, and files "are not automatically deleted."
- No API key is needed, output is MP3 by default, and an internet connection is required.
- The document names `en-US-MichelleNeural` as the default voice in its voice list and notes, while the converter example shows `--voice en-US-AriaNeural` with default next to it, so the effective default must be read from the actual run, not assumed.

## Failure modes this checker watches

### Text drift between request and synthesis
The spoken text differs from the intended text: a paragraph is truncated, a number is read differently than written, or an edited version is spoken while the earlier draft is what gets quoted in writing. Audio cannot be skimmed, so the drift survives longer than a text error would.

### Trigger words spoken aloud
The filtering the skill promises fails or is bypassed by the script route, and the word "tts" or an instruction phrase is read out at the start of the clip. The result sounds careless and tells the listener the machinery leaked into the message.

### Wrong voice or prosody
The delivered clip uses a different voice, rate, or pitch than requested, often because a saved `~/.tts-config.json` preference silently overrode the per request intent, or the assumed default voice was not the one the converter used. For accessibility and presentation uses, the wrong rate alone can make the audio unusable.

### Wrong or stale file delivered
Because temp files are not automatically deleted and names are generated per run, an earlier clip with a similar name can be attached or sent instead of the new one. The recipient hears last week's message delivered as today's.

### Subtitle mismatch
The subtitle JSON saved with `--save-subtitles` belongs to a different text or a different run, so its word timings drift from the audio. Anyone relying on the subtitles for accessibility or editing is misled in a way that is tedious to detect by ear.

## Procedure

1. Record the exact source text, the method used (built-in `tts` tool or `tts-converter.js`), and every option set: voice, language, rate, pitch, volume, format, and output path. Refuse to verify audio whose source text is unavailable.
2. Read `~/.tts-config.json` with `config-manager.js --get` and note any saved preference that could have overridden the requested settings.
3. Confirm the delivered file path is the `--output` path or the MEDIA path returned by this run, and check its modification time against the run time to rule out a stale temp file.
4. Transcribe or otherwise re-read the delivered audio and compare it against the source text word for word, noting dropped, added, or reordered passages and any spoken trigger words.
5. Where a subtitle JSON exists, check that its text and final timing correspond to this audio and this source text, not to another run.
6. Verify the file exists, is non-empty, and is in the claimed format (MP3 by default), and that its duration is plausible for the text length at the stated rate.
7. Confirm the voice and language heard match the requested voice name; where the request named no voice, state which voice the run actually used rather than calling it the default.

## Verdict form

`EDGE-TTS-VERIFY: PASS` or `EDGE-TTS-VERIFY: FAIL <mode> <evidence>`, with fields: source text length, method and options, config overrides found, file path and timestamp checked, transcription differences found.

## Worked example

An example run: a user asks for a two paragraph announcement read slowly at rate -20 percent in `en-US-GuyNeural`. The delivered clip opens by saying the word "tts," runs at normal speed, and ends mid sentence. The checker reads the config, finds a saved default voice and rate that were applied instead of the request, and compares the transcription against the source text, finding the trigger word spoken and the final sentence missing. Verdict: FAIL text-drift, evidence naming the spoken trigger word, the config override, and the missing closing sentence.

## Limits

This checker can compare audio against source text and settings; it cannot judge whether a voice suits the content or whether the pronunciation of names and terms will satisfy the listener. Transcription based comparison can miss subtle mispronunciations, and very long audio makes a full word for word comparison expensive, in which case the checker samples and says so. It cannot verify Microsoft's service side availability or voice quality beyond the file produced.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "edge-tts-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
