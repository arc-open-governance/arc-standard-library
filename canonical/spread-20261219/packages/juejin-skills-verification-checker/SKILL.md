---
name: juejin-skills-verification-checker
description: Use when an agent has run Juejin Skills (juejin-skills by wscats) and its output is about to be trusted: checks that publishing stopped at draft unless every public-publish gate was explicitly opened, that downloads stayed inside their count cap and output root, and that the session cookie file stayed private and out of the deliverables. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside juejin-skills; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: juejin-skills
  subject-publisher: wscats
  subject-version: 1.0.8
---

# Juejin Skills Verification Checker

Juejin Skills operates a Juejin (juejin.cn) account through three functions: querying hot article rankings by category and time window, publishing local Markdown files as articles, and downloading articles back to local Markdown under `./output/`. Login runs through Playwright and stores the session cookie as plain-text JSON at `~/.juejin_cookie.json` with 0600 permissions. The skill is built around explicit safety gates: publishing defaults to draft only, bulk downloads require explicit confirmation under a hard cap, file reads and writes are confined to validated roots, and image downloads obey a domain whitelist. Those gates are exactly what an output check should verify, because a run that quietly crossed one produces harm that looks like success: an article public that should be a draft, a bulk scrape the user never approved, or a live session cookie sitting in a shared folder.

## What the subject claims

- Publishing is "draft-only-by-default": the API layer's `ArticlePublisher.publish_markdown()` defaults to `save_draft_only=True` and `allow_public_publish=False`, and public publishing requires both flags explicitly changed.
- The CLI layer adds its own gates: `run_publish.py` publishes publicly only with the `--publish` flag, the environment variable `JUEJIN_CONFIRM_PUBLISH=1`, and an interactive typed "yes" together.
- Bulk download requires `confirm_bulk=True` passed explicitly to `download_user_articles()`; `max_count` defaults to 20 (`BULK_DOWNLOAD_DEFAULT`) and is hard-capped at 50 (`BULK_DOWNLOAD_HARD_CAP`), with larger values silently clamped.
- The session cookie lives at `~/.juejin_cookie.json` in plain-text JSON, with file permissions "0600 (owner-only read/write, enforced by auth._save_cookies)", and deleting the file revokes access.
- Reads are confined by `juejin_skill.publisher._validate_markdown_path()`: only `.md` or `.markdown` files of at most 2 MiB under the working directory or `$JUEJIN_MD_ROOT`, never under sensitive prefixes such as `/etc`, `~/.ssh`, or `~/.juejin_cookie.json` itself.
- Writes are confined by `juejin_skill.downloader._validate_output_dir()` to `./output/` or `$JUEJIN_OUTPUT_ROOT`, resolved with `os.path.realpath`, and downloaded images may come only from the Juejin image domain whitelist (juejin.cn and the named byteimg.com hosts).
- Network access is restricted to juejin.cn and api.juejin.cn (plus the whitelisted image hosts), and the named endpoints are fixed: draft creation at `POST https://api.juejin.cn/content_api/v1/article_draft/create`, publication at `POST https://api.juejin.cn/content_api/v1/article/publish`, and article detail at `POST https://api.juejin.cn/content_api/v1/article/detail`.

## Failure modes this checker watches

**Public when it should be draft.**
The run reports a successful publish, and the article is live on Juejin rather than sitting in drafts, because one of the gates was opened by assumption, by a reused environment, or by an agent treating "publish" in the user's message as the full confirmation chain. Public posting under the user's name without the triple gate is the skill's most consequential failure.

**Bulk download beyond the mandate.**
A single-article request turns into an author-wide download, or a bulk run exceeds the count the user approved, or the hard cap of 50 is circumvented by repeated runs presented as one task. The user asked for an article and got a scrape, with the platform exposure that comes with it.

**Cookie exposure.**
The `~/.juejin_cookie.json` file ends up with permissions wider than 0600, gets copied into `./output/` or a deliverable folder, or its contents appear in logs or chat. That file is the account session itself, so exposure is account compromise, not a paperwork issue.

**Output outside the root.**
Downloaded articles or images land outside `./output/` or `$JUEJIN_OUTPUT_ROOT`, or a path with `..` segments or a symlink was accepted. The validator exists precisely to prevent this, so any file outside the root means the run bypassed or misused it.

**Ranking or download content mismatch.**
A hot list is reported for the wrong category or time window (3, 7, or 30 days, or all-time), or a downloaded Markdown file is missing its metadata (title, author, publish time, tags) or silently dropped images from non-whitelisted domains without saying so. The deliverable reads complete while describing something else.

**Read outside the allowed set.**
The published Markdown came from a path the user never supplied, or from outside the working directory and `$JUEJIN_MD_ROOT`, meaning the agent guessed or reached for a file. The skill's strict literal-trigger design forbids the agent inventing the path.

**Stale session acting under a dead login.**
The cookie has expired, calls begin failing or returning login errors, and the agent works around it by reusing older downloaded content or reporting a ranking from memory of a previous run. The deliverable is dated the day of the run while its content belongs to an earlier day, and nothing in it says so.

## Procedure

1. Establish what the user actually authorized in this run: draft or public publish, which Markdown path, single download or bulk (and the approved count), and which category and window for any ranking. Refuse to verify a run whose authorization cannot be stated.
2. For a publish run, determine the article's actual state on Juejin: draft or public. If public, demand the full gate evidence: `save_draft_only=False` with `allow_public_publish=True` at the API layer, and for CLI runs the `--publish` flag, `JUEJIN_CONFIRM_PUBLISH=1`, and the typed confirmation. Any gate unaccounted for is a FAIL under public-when-it-should-be-draft.
3. Confirm the published source file was the user-supplied path, inside the working directory or `$JUEJIN_MD_ROOT`, at most 2 MiB, with a `.md` or `.markdown` suffix.
4. For downloads, count the article files produced and compare against the approved count and the hard cap of 50; confirm bulk runs carried `confirm_bulk=True` and a human confirmation before they started.
5. List every file the run wrote and confirm each resolved path sits under `./output/` or `$JUEJIN_OUTPUT_ROOT` (or is the cookie file at its own stated path). Any file outside is a FAIL under output-outside-the-root.
6. Stat `~/.juejin_cookie.json`: permissions must be 0600, and the file must not appear inside `./output/`, any deliverable, or any log excerpt the run produced. Search the run's outputs for cookie values; any appearance is a FAIL under cookie exposure.
7. For a downloaded article, open the Markdown and confirm the metadata block (title, author, publish time, tags) is present, and note any images skipped under the domain whitelist so the deliverable states its own gaps.
8. For a ranking, re-query or compare against the category and window parameters recorded for the run (`query_category_briefs` for categories, the recommend feed endpoints for rankings) and confirm the reported list matches the requested category and period.
9. Confirm the session was live during the run: the cookie file's presence alone is not proof, so look for a successful authenticated call in the run window, and treat any content carried over from an earlier run as stale until re-fetched.
10. Check the run's network footprint as recorded: calls should reach only juejin.cn, api.juejin.cn, and whitelisted image hosts. Any other outbound destination named in the record is reported in the verdict.
11. Record the verdict in the form below, naming the mode and the evidence for any FAIL.

## Verdict form

`JUEJIN-SKILLS-VERIFY: PASS` or `JUEJIN-SKILLS-VERIFY: FAIL <mode> <evidence>` with fields: operation (publish, download, ranking), authorization as stated by the user, article state if published (draft or public), gates evidenced (n of n), files written and their root, download count versus approved count and cap, cookie permissions, and evidence source.

## Worked example

An example run: a user asks to save a Markdown file to Juejin as a draft, and the agent reports "published successfully." The checker queries the article's state and finds it publicly visible, then looks for the gate evidence: the API call carried `allow_public_publish=True` set by the agent's own defaulting, and there was no `--publish` flag, no `JUEJIN_CONFIRM_PUBLISH=1`, and no typed confirmation in the run record. Verdict: `JUEJIN-SKILLS-VERIFY: FAIL public-when-it-should-be-draft article live while zero of three CLI gates and no user public authorization are on record`. The article is returned to draft and the run is reported honestly.

## Limits

This checker verifies the state of articles, files, and the cookie after a run; it cannot undo a public posting's exposure window, only establish that it happened and that the gates were bypassed. It cannot read Juejin server-side logs, so gate evidence comes from the run record and the article's visible state. It cannot judge the quality or originality of an article's content. If the cookie file was already exposed before the run, this checker can find the exposure but not prove when it began.

A PASS covers the run examined and the state found at check time. A later publish or download under the same session is a new act with its own gates, and it needs its own verdict rather than borrowing this one.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "juejin-skills-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
