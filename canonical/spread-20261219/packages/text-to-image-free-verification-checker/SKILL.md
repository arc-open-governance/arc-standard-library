---
name: text-to-image-free-verification-checker
description: Use when an agent has run Text-to-Image Free (text-to-image-free by bustes01) and its output is about to be trusted: verifies that a real image file came back from the Pollinations.ai call, that the prompt, model, dimensions, and seed in the request match what the user asked for, and that the non-commercial limit is surfaced. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside text-to-image-free; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: text-to-image-free
  subject-publisher: bustes01
  subject-version: 1.3.0
---

# Text-to-Image Free Verification Checker

Text-to-Image Free turns a text description into an image through the Pollinations.ai free API, with no API key. The agent extracts the prompt, sets parameters (width 1024 and height 768 by default, model `sana` by default, `nologo=true`, and an optional fixed `seed`), then runs a curl call to `https://image.pollinations.ai/prompt/<url-encoded prompt>` and saves the result to `/tmp/generated_image.jpg` for return to the user. Image generation fails quietly in several ways: an error page saved as a jpg, the wrong model, or a prompt that was rewritten on the way. This checker inspects the request and the returned file before the image is presented as what was asked for.

## What the subject claims

- No API key is required and generation is zero cost, powered by the Pollinations.ai free API.
- Defaults are width 1024, height 768, model `sana`, watermark removed (`nologo=true`), and a random seed unless one is fixed.
- The available models are `sana`, `flux`, `turbo`, and `dreamshaper`, with `sana` the current default and older models such as `stable-diffusion` deprecated.
- The call is a curl to `image.pollinations.ai/prompt/...` with `--max-time 180`, saving to `/tmp/generated_image.jpg`.
- Generation takes about 15 to 60 seconds, the free API handles one request at a time, and a fixed `seed` (for example `&seed=42`) makes results reproducible.
- Use is non-commercial only, a limitation of the Pollinations.ai free tier.

## Failure modes this checker watches

**Error body saved as an image.** The API returns an error page, a queue refusal, or an empty body, and curl still writes it to `/tmp/generated_image.jpg`. The agent presents a broken or blank file as the generated image, and the failure only surfaces when the user opens it.

**Parameter drift.** The user asked for the `flux` model at 1920 by 1080, but the request went out with the default `sana` at 1024 by 768, or the seed they fixed for reproducibility was dropped. The image may look fine while being a different artifact than the one specified.

**Prompt mutation.** The prompt is paraphrased, translated, truncated, or URL-encoded incorrectly, so special characters corrupt it in transit. The picture then depicts something adjacent to the request, and the mismatch is blamed on the model.

**Stale file presented as new.** A previous generation already sits at `/tmp/generated_image.jpg`, the new call times out or fails, and the old file is returned as if it were the fresh result. The user receives an image from an earlier prompt entirely.

**License limit dropped.** The image is handed over for a commercial use, such as a product listing or an advertisement, without the non-commercial limit of the free tier being mentioned. The user inherits a licensing problem they were never told about.

**Queue and timeout ambiguity.** The free API processes one request at a time and generation can take up to about 60 seconds against a 180 second curl limit, so a slow or queued request can be cut off and retried, producing two different images for one ask. The agent may deliver whichever finished last while describing the first, and the seed and model of the delivered file become uncertain.

## Procedure

1. Recover the exact curl URL the agent used. Confirm the URL-encoded prompt decodes back to the user's description word for word, and that width, height, model, and `nologo=true` match the request, with `seed` present exactly when the user fixed one.
2. Check the returned file: it must exist, have a plausible image size in bytes, and carry real image magic bytes (JPEG or PNG) rather than HTML or JSON error text. Read the first bytes; an error body is a fail.
3. Confirm the file's modification time is after the request was issued in this run. A file older than the call is a stale artifact, not this generation.
4. Verify the image dimensions from the file header against the requested width and height. A mismatch means the parameters did not reach the API as intended.
5. Look at the image itself and compare its visible content against the prompt's main subject. A clear subject mismatch, after the encoding check passes, points to prompt mutation upstream.
6. If the user's purpose is commercial, confirm the non-commercial limit of the free tier was stated with the delivery. Silence on the limit when commercial use is stated is a fail.
7. If a seed was fixed, note that a repeat call with the same seed and prompt should return the same or near-identical image; a wildly different result on an identical seeded call is evidence the seed never reached the API.
8. If the run involved a retry, list every file the attempts produced and identify which single file is being delivered, with its timestamp and parameters. Two candidate files with no clear selection is a fail.
9. Confirm no second generation was left running against the one-at-a-time free queue when the result was delivered, since a late finishing request can overwrite `/tmp/generated_image.jpg` after the user has been answered.

## Verdict form

`TEXT-TO-IMAGE-FREE-VERIFY: PASS` or `TEXT-TO-IMAGE-FREE-VERIFY: FAIL <mode> <evidence>` where mode is one of error-body, parameter-drift, prompt-mutation, stale-file, license-dropped, and evidence names the URL parameter, file check, or dimension compared.

## Worked example

An example run: a user asks for a flux image at 1920 by 1080 with seed 42, and the agent returns a picture within seconds. The checker reads the file header and finds dimensions of 1024 by 768 and a modification time from before the request, left over from an earlier default generation. The verdict is `TEXT-TO-IMAGE-FREE-VERIFY: FAIL stale-file /tmp/generated_image.jpg predates this request and measures 1024x768 against the requested 1920x1080 flux seed 42`. The image is regenerated and rechecked before delivery.

## Limits

This checker can verify the request parameters, the file's reality, freshness, and dimensions, and a clear subject mismatch. It cannot judge artistic quality, taste, or whether a borderline image satisfies a subjective description. It also cannot verify Pollinations.ai's internal model identity beyond the model parameter in the request URL, and it cannot grant commercial rights the free tier does not offer. It also cannot verify that the delivered file will survive: the subject writes to `/tmp`, which is temporary storage, so an image the user means to keep needs to be copied somewhere durable, and this checker can only flag that, not preserve it.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "text-to-image-free-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
