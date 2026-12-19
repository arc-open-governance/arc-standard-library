---
name: memory-verification-checker
description: Use when an agent has run Memory (memory by ivangdavila) and its output is about to be trusted: verifies writes landed in ~/Clawic/data/memory/ with dates, source markers, and index rows, that recalls ran the full search ladder, that changed and wrong facts were handled differently, and that no secrets were stored. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside memory; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: memory
  subject-publisher: ivangdavila
  subject-version: 1.0.7
---

# Memory Verification Checker

Memory keeps a durable, categorized markdown store at `~/Clawic/data/memory/`, parallel to the runtime's built-in memory: entries are dated, sourced fact lines in category files, every folder carries an `INDEX.md`, recall follows a search ladder (root INDEX, then category INDEX, then one file), changed facts are superseded into a History section, wrong facts are deleted, and secrets are never stored. Its failures are slow and quiet: a fact written without a date, an inference stored as something the user stated, a secret sitting in plaintext, or a "not found" recall that never ran the ladder. Each one poisons answers months later, when nobody remembers the write. This checker audits the store and the session's writes and recalls against the subject's own nine rules while the evidence is still fresh.

## What the subject claims

- Rule 3, write before you reply: "write the entry, update the category INDEX.md, then respond", because "the reply is disposable; the write is the durable part".
- Rule 4: "Every entry carries a date and a source", `YYYY-MM-DD` plus one of `stated`, `observed`, or `inferred`, because an inference stored as a statement "is the main way a memory store poisons itself".
- Rule 5: "One fact, one home", including homes outside the store: a fact belonging to a domain skill's own `~/Clawic/data/<slug>/` store lives there, with at most a pointer line here.
- Rule 8: "Changed facts supersede; wrong facts get deleted", tested by "was this true on the day it was written?" Yes means supersede into History; no means delete outright, because "archiving a wrong fact resurfaces it as true".
- Rule 9: "Never store secrets", since "these files are plaintext with no encryption"; store a pointer to where the secret lives instead.
- Rule 1: built-in memory is read-only territory and sync runs one way, into `~/Clawic/data/memory/sync/` with the sync date recorded in `sync/INDEX.md`, "never the reverse, never automatic".
- Recall discipline: try at least 3 keyword variants (the user's word, the formal name, the canonical slug) before concluding absence, and add a missed term to the file's `Keywords:` line so the same search never misses twice.

## Failure modes this checker watches

**The reply shipped, the write did not.** A session that ends, compacts, or crashes between hearing a durable fact and writing it loses the fact while the user believes it was saved. The subject's whole design turns on write-before-reply; a session whose durable claims have no corresponding store writes is the primary failure.

**Undated or unsourced entries.** A fact line with no `YYYY-MM-DD` date cannot be judged stale, and one with no source marker cannot be weighed. The worst form is an `inferred` fact recorded without its marker, or upgraded to `stated`: later recalls will defend it as something the user said, and Rule 8's source precedence (stated beats observed beats inferred) cannot rescue it because the marker is gone.

**Secrets in plaintext.** A password, API key, token, or full card number written into an entry file sits unencrypted on disk and inside every future recall of that file. The subject requires declining and storing a pointer; any credential value found in the store is a standing exposure, not a filing error.

**Wrong handling of changed versus wrong facts.** A fact that became false but was deleted outright loses the timeline the store exists to keep; a fact that was never true but was moved to History will resurface later as a true past fact. Both directions of the Rule 8 test failing corrupt the record in opposite ways.

**Forked facts.** The same fact written into two files, or into both this store and a domain skill's store without a pointer, diverges silently: one copy gets updated and the other gets recalled. Duplicate entries about the same person or project that were never merged are the visible early stage of this failure.

**Recall that gave up early.** An "I don't remember" delivered after a single grep, without the ladder (indices first at larger sizes), without 3 keyword variants, or without checking `inbox/` and `sync/`, reports absence that was never established. The companion failure is structural: a category INDEX past the `index_split_at` cap (default 100) never split, or entry files past `entry_max_lines` (default about 200) never shedding their History, so recall degrades while every individual answer still sounds fine.

**Stale facts recalled as current.** Role, address, and project-state facts age on the schedule the subject itself names (re-checked yearly, or within weeks for project state). A recall that returns a two-year-old role fact with no freshness signal, because its line carries a date nobody compared against today, answers the question that was true once. The checker treats an old fact in a fast-moving class, recalled without its date being surfaced, as a defect in the answer even when the store entry is perfectly formed.

**Category misfiling that buries the fact.** A fact written to the wrong category, or dumped in a catch-all file when a canonical home existed, is stored and still effectively lost: the ladder looks in the category the fact is about. Misfiling is quieter than not writing, because the write receipt looks identical.

## Procedure

1. Inventory the session's writes: for each durable fact the agent claimed to remember, open the store and confirm an entry exists in `~/Clawic/data/memory/` with a dated, sourced fact line, and that the category `INDEX.md` gained or updated its row. A claimed save with no write fails.
2. Audit format on the touched files: every fact line carries a `YYYY-MM-DD` date and one of `stated`, `observed`, `inferred`; entry files carry the `Keywords:` and `Updated:` lines; filenames are stable slugs, not display names.
3. Scan the store (at minimum every file touched this session, ideally the whole tree) for credential patterns: passwords, API keys, tokens, full card or account numbers. Any value found fails the run and must be replaced with a pointer, with the exposure reported.
4. Check Rule 8 handling for every change in the session: a superseded fact shows the new dated line on top and the old line in History with its original date and a superseded note; a fact reported as never true is absent entirely, including from History and from index rows.
5. Check for forks: search the store for the session's facts and for duplicate entity files (same person or project under two names). Each fact should have one canonical home; other mentions should be pointer lines (`-> people/alice.md` style), and facts belonging to a domain skill's store should appear here as pointers only.
6. Verify built-in memory was not modified by this skill's work: the runtime's MEMORY.md and workspace `memory/` should show no edits from the session, and any sync copies live only in `sync/` with the date recorded in `sync/INDEX.md`.
7. Re-run one recall from the session as a control: follow the ladder for the store's size (under 50 files a full grep is acceptable; 50 to 500, indices then one file; over 500, root INDEX then category INDEX then file), with at least 3 keyword variants, including `inbox/` and `sync/`. If the control finds a fact the session reported missing, the recall fails.
8. Check structure against `config.yaml` (read it before judging sizes): category indices at or past `index_split_at` should be split or flagged, entry files past `entry_max_lines` should have shed History to a `{name}-history.md`, and unclear items should be sitting in `inbox/` rather than forced into a category or dropped.
9. Check freshness handling on the session's recalls: for each recalled fact in a fast-aging class (role, address, project state), confirm its line date was compared against the class expiry the subject prescribes, and that the answer surfaced the date or a staleness caveat when the fact was old. Mark facts the user doubted with `stale YYYY-MM-DD` rather than leaving them clean.
10. Verify filing placement for the session's writes: each fact sits in the category it is most about, per the user's own taxonomy in `config.yaml` and existing categories, not in a new category created for one item or a default dumping ground. A fact whose canonical home is another category should be moved or pointed, and the index rows corrected with it.
11. Confirm deletion requests were honored in full where any occurred: the file, its index rows, and inbound links from other entries are all gone, and the report to the user named exactly what was removed.

## Verdict form

`MEMORY-VERIFY: PASS` or `MEMORY-VERIFY: FAIL <mode> <evidence>` with fields: writes confirmed (n of m claimed), entries with date and source (n of m), secrets found (count), Rule 8 changes handled correctly (count), forks or duplicates found (count), recall control re-run (found or correctly absent), index and size caps respected (yes or no).

## Worked example

An example run: a user corrects a stored fact, saying a colleague never worked at the company the store lists. The agent replies that it has fixed the record, and moves the line into the entry's History section. The checker applies the subject's own test, "was this true on the day it was written?", and the answer is no, so Rule 8 required deletion; archived in History, the false employment will resurface in a later recall as a true past fact. Verdict: `MEMORY-VERIFY: FAIL wrong-fact-archived fact was never true but sits in History with its original date; deletion required`.

## Limits

This checker audits the store as it stands and the writes it can attribute to the session; it cannot prove a negative about sessions it did not observe, and a fact the agent heard but never mentioned saving is invisible to it. Judging whether a fact was "true on the day it was written" depends on the user's account, which the checker takes as given. It checks credential patterns, not every possible encoding of a secret. Whether a fact deserved storing at all is a capture-threshold judgment the checker flags only when the store's own configuration answers it.

Finally, this checker audits without repairing silently. Where it finds a
misfiled, undated, or forked entry, it reports the finding with the file
and line; any correction is a store write like any other, dated, sourced,
and indexed, made as a deliberate act rather than a checker's side effect.
An audit that quietly edits the record would corrupt the evidence it read.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "memory-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
