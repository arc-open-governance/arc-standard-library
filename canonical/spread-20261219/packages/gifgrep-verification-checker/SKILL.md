---
name: gifgrep-verification-checker
description: Use when an agent has run Gifgrep (gifgrep by steipete) and its output is about to be trusted: verifies that reported GIF results match the JSON the provider returned, that downloads are the results they claim to be, and that extracted stills and sheets come from the stated source GIF at the stated timestamps and frame counts. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside gifgrep; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: gifgrep
  subject-publisher: steipete
  subject-version: 1.0.1
---

# Gifgrep Verification Checker

Gifgrep searches GIF providers, Tenor and Giphy, from the command line. The workflow the document names GIF-Grab is search, preview, download, then extract: `gifgrep cats --max 5` for a quick search, `gifgrep search --json cats` for structured results, `--download` to save a result into `~/Downloads`, and `gifgrep still` or `gifgrep sheet` to pull a single frame or a grid of sampled frames out of a GIF. The outputs are small and casual, which is exactly why errors slip through: the wrong GIF attached to a message, a sheet built from a different file than the one discussed, a result credited to the wrong provider. This checker ties each artifact back to the search that produced it.

The checker works from the `--json` array wherever it exists, because that is the one output a summary cannot quietly reshape.
Downloads and extracted images are then tied back to entries in that array by identity, not by filename resemblance.
Filenames repeat and folders accumulate; result IDs do not.

## What the subject claims

- Providers are selectable with `--source auto|tenor|giphy`; `GIPHY_API_KEY` is required for the Giphy source, while `TENOR_API_KEY` is optional because a Tenor demo key is used if it is unset.
- `--json` prints an array of results with the fields `id`, `title`, `url`, `preview_url`, `tags`, `width`, and `height`, and `--format` gives pipe-friendly single fields such as `url`.
- `--download` saves to `~/Downloads`, and `--reveal` shows the last download in Finder.
- Stills come from `gifgrep still ./clip.gif --at 1.5s -o still.png`, and sheets from `gifgrep sheet ./clip.gif --frames 9 --cols 3 -o sheet.png`, a single PNG grid of sampled frames tunable with `--frames`, `--cols`, and `--padding`.
- CLI still previews with `--thumbs` work only in Kitty and Ghostty terminals.

## Failure modes this checker watches

**Result list reshaped.** An agent summarizing a search can drop, reorder, or retitle results until the "top result" it recommends is not the provider's first result at all. Because GIF choice is usually made from the summary, the reshaping decides what gets sent.

**Download is not the selected result.** With `--download --max 1`, the file saved is whichever result the tool ranked first under the active source. If the agent described a different result from the list, the file in `~/Downloads` and the description part company, and the wrong reaction GIF goes out under a confident caption.

**Provider misattribution.** Under `--source auto`, results can come from either provider, and a Tenor demo-key result has rate and catalog limits a keyed result does not. Crediting a result to Giphy that Tenor served, or the reverse, corrupts any later attempt to reproduce the search.

**Still or sheet from the wrong source or time.** A still claimed to be at 1.5 seconds, or a sheet claimed to sample 9 frames in 3 columns, can be generated from an older file of the same name or with different parameters. The grid looks authoritative precisely because it is a picture of the file, whichever file it was.

**Dimension and identity drift in JSON.** The JSON fields include `width` and `height` for each result. A summary that reports different dimensions, or links a `preview_url` where the full `url` was promised, sends the reader to a smaller or different artifact than the one described.

## Procedure

1. Recover the exact command, including the query, `--max`, `--source`, and whether `--json` or `--format` was used, plus which API key state applied (Giphy key set, Tenor key set, or Tenor demo key).
2. Re-run or retrieve the search in `--json` form and treat that array as the source of truth. Match each result the agent presented, by `id`, `title`, and `url`, against the array in order.
3. For a download, identify the file created in `~/Downloads` by timestamp, open it, and compare it against the `preview_url` and `url` of the result it is claimed to be. A mismatch in content or dimensions fails the run.
4. For a still, confirm the source GIF path, the `--at` timestamp, and that the timestamp falls inside the GIF's actual duration. For a sheet, confirm `--frames` and `--cols` by counting the grid cells in the PNG.
5. Confirm the provider named in any report matches the source that served the results, and note demo-key use where it applied, since it bounds reproducibility.
6. Check that dimensions quoted anywhere come from the JSON `width` and `height` fields of the same result, not from the downloaded file's possibly resized local copy.
7. If `--format url` output was piped onward, confirm the URLs handed off are the full `url` values and not `preview_url` values, which are smaller renditions.
8. Confirm the `--max` value in the command matches the number of results the agent claims to have considered; a short list presented as exhaustive fails when the cap was set low.
9. For a still, view the extracted PNG and confirm it is a frame of the named GIF at a plausible moment, not a blank or first-frame placeholder produced when the timestamp exceeded the GIF's length.
10. Record whether previews relied on `--thumbs`, and if so whether the terminal was Kitty or Ghostty, the only terminals the document supports for that feature.

## Verdict form

`GIFGREP-VERIFY: PASS` or `GIFGREP-VERIFY: FAIL <mode> <evidence>`, with fields: query, source, key state, results matched, download verified, still or sheet parameters, provider named.

## Worked example

An example run searches for a handshake GIF, downloads the top result, and builds a 9-frame sheet for a pull request.
The checker counts the sheet's grid and finds 6 frames in 2 columns.
The file's modification time also predates the search.
The sheet was generated from an earlier download still sitting in the folder under the same name.
The verdict is FAIL sheet-from-wrong-source, with the grid count and timestamp as evidence.
The sheet is regenerated from the verified download before it goes on the pull request.

## Limits

This checker verifies identity and provenance of results and artifacts.
It does not judge whether a GIF is funny, appropriate, or licensed for the intended use.
Providers change catalogs and rankings, so a later re-run may not reproduce the same order; the checker relies on the JSON captured at run time where available.
It cannot verify what a TUI user saw on screen beyond the commands and outputs recorded.
Demo-key Tenor searches may not be reproducible later, and the verdict says so when that key state applied.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "gifgrep-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
