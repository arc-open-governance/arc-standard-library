---
name: ocr-local-verification-checker
description: Use when an agent has run OCR - Local (No API Key) (ocr-local by shaw555) and its output is about to be trusted: verifies the extracted text against the source image, checks the language flag matches the image content, and confirms the run was genuinely local with the right script and options. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside ocr-local; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: ocr-local
  subject-publisher: shaw555
  subject-version: 1.0.0
---

# OCR - Local (No API Key) Verification Checker

OCR - Local extracts text from images by running `node {baseDir}/scripts/ocr.js <image>` with Tesseract.js, entirely on the local machine, with language selection through `--lang` (default `chi_sim+eng`) and an optional `--json` output mode. Its output is plain extracted text, which looks authoritative the moment it lands in a document, a search index, or a downstream answer. OCR errors are silent: a misread digit in an amount, a dropped line, or Chinese characters recognized under the wrong language pack all pass casual inspection. This checker compares the extraction against the image itself before the text is trusted.

## What the subject claims

- It runs "100% local, no API key required" using Tesseract.js, installed as the npm package `tesseract.js`, with `node` as the only required binary.
- Language support is Chinese simplified (`chi_sim`), Chinese traditional (`chi_tra`), and English (`eng`), combined with `+`, and the default is `chi_sim+eng`.
- The entry point is `scripts/ocr.js`, invoked as `node {baseDir}/scripts/ocr.js /path/to/image.jpg`, with `--json` switching output from plain text to JSON.
- The first run downloads language data of about 20MB per language and later runs are cached locally.
- It "works best with clear, high-contrast images" and warns that "for handwritten text, accuracy may vary".

## Failure modes this checker watches

**Wrong language pack for the image.** Running a Traditional Chinese screenshot under the default `chi_sim+eng`, or an English document under a Chinese pack, produces plausible looking but wrong characters throughout. The output rarely looks broken, so the error survives into whatever quotes it. The checker treats a language mismatch as a failed run, not a quality quibble.

**Silent character substitution in numbers and names.** Tesseract confuses look-alike glyphs: 0 and O, 1 and l, 5 and S, and similar pairs in Chinese characters. In an invoice total, a date, or a part number, one substituted character changes the fact while the surrounding text reads fine. Fields that carry money, dates, or identifiers need character level scrutiny, not a skim.

**Dropped or reordered regions.** Low contrast areas, rotated text, and multi-column layouts can lose whole lines or interleave columns, so the extraction is fluent but incomplete or scrambled. A missing disclaimer line or a swapped column in a table is exactly the kind of loss a quick read will not notice.

**Truncated or partial output presented as complete.** A run interrupted mid-page, or one where the image path pointed at a thumbnail or preview instead of the full image, yields a short extraction that still looks like a finished result. Length and coverage must be checked against the visible content of the source image.

**Non-local or substitute extraction.** The skill's value is that nothing leaves the machine. If the text was actually produced by a cloud OCR service, a different tool, or the agent's own visual guess dressed up as OCR output, the privacy premise and the reproducibility of the run are both gone. Provenance of the text matters as much as its content.

**Handwriting and low quality input over-trusted.** The subject itself warns accuracy varies for handwriting and depends on clear, high-contrast images. An extraction from a blurred photo or handwritten note that is quoted without a confidence caveat converts a weak read into a stated fact.

**Orientation and preprocessing surprises.** A sideways or upside-down scan, a photo taken at an angle, or a screenshot with a dark background and light text can each cut accuracy sharply while still returning a full page of text. The output gives no confidence score, so a badly oriented source and a clean one look identical in the result. The checker treats any extraction from a rotated or inverted source as suspect until a sample region is compared.

**Invented completion of illegible text.** When part of an image is blurred, cropped, or obscured, a helpful agent may smooth the OCR output into what the text probably said, filling gaps with plausible words. That turns a recognition task into authorship: the quoted text now contains words that are in no image. Any word in the output that cannot be pointed to in the image is a fabrication, however reasonable it reads.

## Procedure

1. Identify the exact source image file the run used, and confirm it is the full resolution original, not a thumbnail, preview, or a different page of the same document.
2. Recover the exact command: confirm `scripts/ocr.js` was the entry point, and record the `--lang` value and whether `--json` was set. If no command record exists, treat the output as unverified provenance.
3. Match the language flag to the image: Simplified Chinese content requires `chi_sim`, Traditional requires `chi_tra`, English requires `eng`, mixed content requires the combined form. A mismatch fails the run; re-run with the correct pack before comparing text.
4. Read the image directly and transcribe three sample regions independently (top, middle, bottom, or the regions carrying key facts). Compare them character by character against the OCR output.
5. Check every number, date, amount, and proper name in the output against the image glyph by glyph, watching the known confusable pairs (0/O, 1/l/I, 5/S, 8/B) and punctuation.
6. Check coverage: count the visible text blocks in the image (headings, paragraphs, table rows, captions, footers) and confirm each appears once, in reading order, in the output. Note any block missing.
7. If `--json` output was used, confirm the JSON parses and its text field matches the plain text form; if plain text was used, confirm no formatting was invented (line breaks added by the agent are not OCR output).
8. Confirm locality: the run should show the local `tesseract.js` install and, on a first run, the cached language data download. Any network call to an external OCR endpoint fails the provenance check.
9. For handwriting or low contrast sources, require the result to carry an accuracy caveat; an uncaveated quotation of such an extraction fails.
10. Check orientation and legibility of the source: if the image is rotated, inverted, or low contrast, require either a corrected re-run or an explicit caveat attached to the output before it is used.
11. Diff the output against the image for invented text: pick any sentence that reads unusually smoothly for OCR and locate every one of its words in the image. A word that cannot be located fails the run as an invented completion.
12. Record the image file name, its dimensions, and the command in the verdict evidence, so a later reader can reproduce the run exactly rather than trusting a floating block of text.

## Verdict form

`OCR-LOCAL-VERIFY: PASS` or `OCR-LOCAL-VERIFY: FAIL <mode> <evidence>` with fields: image file checked, `--lang` value used, sample regions compared (count), numeric fields checked (count), missing blocks (count), provenance (local script run confirmed or not).

## Worked example

An example run: an agent OCRs a Traditional Chinese receipt image with the default command and reports a total amount and a date. The checker notes the command used the default `chi_sim+eng` against Traditional characters, then compares the total against the image and finds one digit read as 8 where the image shows 3. Verdict: `OCR-LOCAL-VERIFY: FAIL wrong-language-pack lang=chi_sim+eng on chi_tra source; amount digit mismatch at total field`. The run is repeated with `--lang chi_tra+eng` and the amount is rechecked before the figure is used.

## Limits

This checker samples regions rather than re-reading every character of a long document, so isolated errors outside the sampled regions and outside the numeric and name fields can survive. It cannot judge whether the image itself is authentic or unaltered. It verifies the extraction against the image as presented; if the wrong image file was supplied to both the subject and the checker, the check passes on the wrong source. It does not assess translation quality if the extracted text is later translated.

Finally, this checker is a verification instrument, not a second OCR engine.
Where it re-runs the subject, it does so only to compare outputs on the
same image and language settings. A disagreement between two runs is
evidence to present to the user, not a tie the checker breaks silently.
The image, the command, and the comparison samples are the record.

The verdict names the image and language settings it checked, because
an extraction is only ever verified for the image it came from. The
same text produced from a different scan of the same page is a new
run and earns no borrowed confidence from this one's PASS.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "ocr-local-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
