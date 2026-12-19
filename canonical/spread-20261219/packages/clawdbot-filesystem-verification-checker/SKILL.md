---
name: clawdbot-filesystem-verification-checker
description: Use when an agent has run Filesystem Management (clawdbot-filesystem by gtrusler) and its output is about to be trusted: verifies that list, search, copy, tree, and analyze results match the real directory, that batch copies landed where the dry run said they would, and that exclusion patterns and safety claims held. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside clawdbot-filesystem; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: clawdbot-filesystem
  subject-publisher: gtrusler
  subject-version: 1.0.2
---

# Filesystem Management Verification Checker

Filesystem Management gives an agent a `filesystem` command with five operations: `list` with filters and sorting, `search` by name pattern or file content, `copy` for pattern-based batch copying, `tree` for directory structure, and `analyze` for counts, size distribution, and largest files. Its behavior is shaped by `config.json`, which sets defaults such as `maxDepth` and `excludePatterns` covering `node_modules`, `.git`, and `.DS_Store`. Filesystem output is trusted immediately and acted on, cleanup lists get deleted from, copies become backups, so a silent undercount or a copy that went somewhere unexpected turns into real loss. This checker re-reads the directory itself before the output counts.

The checker never takes the skill's word for the state of the disk.
Every number that matters is reconciled against an independent pass over the same tree.
The active config is part of the evidence, because the same command means different things under different exclusions.

## What the subject claims

- `filesystem list` filters by pattern, recurses with depth control, and sorts by name, size, or date, with table, JSON, and list output formats.
- `filesystem search` supports glob and regex patterns plus full-text content search with context lines and include and exclude patterns.
- `filesystem copy` offers a `--dry-run` preview, `--overwrite` control, and `--preserve` for timestamps and permissions.
- Safety features are claimed in the document: "Path Validation" against directory traversal, permission checks before operations, and backup prompts before overwrites.
- `filesystem analyze` reports file counts, size distribution, type analysis, and the N largest files.
- Default exclusions in `config.json` keep `node_modules`, `.git`, and `.DS_Store` out of results.

## Failure modes this checker watches

**Silent undercount from exclusions or depth.** A list or analyze run shaped by `excludePatterns` or `maxDepth` reports a partial directory as if it were the whole. An agent that cleans, archives, or reports from that count acts on a directory that was never fully seen.

**Search that missed matching files.** Content search can skip binary files, excluded paths, or files beyond the traversal depth, and a pattern written as a glob behaves differently than the same string as a regex. A "no matches" result for TODO or a secret pattern is only as good as the coverage behind it.

**Copy landed differently than previewed.** A batch copy run without a dry run, or whose real run diverged from its dry run, can overwrite existing files, flatten directory structure, or land in the wrong destination. The copy log saying success does not establish that the destination now holds what the source held.

**Sort and filter mismatch.** A listing sorted by date or filtered by pattern that quietly applied a different field or a stale config produces a plausible table with the wrong rows on top, which is exactly where an agent reads first when picking the newest or largest files.

**Analyze numbers that do not reconcile.** Reported totals, size distributions, and largest-file lists can disagree with the actual bytes on disk when traversal skipped subtrees. Decisions about what to delete or archive inherit the error.

**Traversal or permission claim not holding.** The document claims path validation and pre-operation permission checks. A copy or listing that followed a path outside the intended root, or overwrote without the claimed prompt, means the safety story and the behavior have parted company.

## Procedure

1. Record the exact command, its flags, and the active `config.json` values for `maxDepth`, `excludePatterns`, and `defaultPath` at the time of the run.
2. For a list or analyze result, recount independently with a plain system listing of the same path. Reconcile the counts both with and without the configured exclusions, and state which population the reported number describes.
3. For a search result, run one independent content search (for example a direct `grep` or `find` pass) over the same tree with no exclusions. Any match the skill missed must be explained by a named exclusion or depth limit before the result is trusted.
4. For a copy, compare the dry-run output, if one was made, against the destination as it now stands: file count, names, sizes, and, where `--preserve` was claimed, timestamps. An overwrite of a pre-existing file that was not flagged fails the run.
5. For analyze output, recompute the total size and the single largest file independently and compare. A discrepancy beyond rounding fails the run.
6. Check that every path touched sits under the intended root. Any result or copied file outside it fails the run on the traversal claim.
7. Refuse to let a list produced by this skill serve as the sole basis for a deletion until steps 2 and 3 have passed on that exact list.
8. For a tree output, walk one deep branch by hand and confirm the depth shown matches the `--depth` value requested, since a truncated tree reads as a smaller project than exists.
9. Where the output format was JSON, parse it. A table that looks right can hide malformed JSON that the next tool in the chain will choke on or silently misread.
10. Confirm timestamps in a date-sorted listing against the files' actual modification times, because a listing sorted by the wrong field puts stale files where the newest should be.
11. Note any permission errors the run reported and confirm they were surfaced to the user as gaps in coverage, not absorbed into a clean-looking total.

## Verdict form

`CLAWDBOT-FILESYSTEM-VERIFY: PASS` or `CLAWDBOT-FILESYSTEM-VERIFY: FAIL <mode> <evidence>`, with fields: command, path, config exclusions applied, independent count, reported count, destination reconciled.

## Worked example

An example run uses `filesystem analyze --path ./logs --stats` before an archive decision.
It reports 1,240 files totaling 860 MB.
The checker's independent recount finds 1,900 files and 2.3 GB.
The gap comes from the config's exclusion patterns, which also matched a `logs/node_modules-cache` subtree holding old rotations.
The verdict is FAIL silent-undercount, with both counts as evidence.
The archive plan is rebuilt from the full population, with the exclusion named in the report.

## Limits

This checker verifies reported results against the directory as it stands at checking time.
A directory being actively written can change between the run and the check, and the checker cannot rewind it.
It does not audit the skill's code, only its observable output.
Very large trees force sampled reconciliation rather than a full recount, and sampled checks are named as such in the verdict.
It cannot recover files a bad copy or cleanup already destroyed; it can only keep the next run from trusting the same numbers.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "clawdbot-filesystem-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
