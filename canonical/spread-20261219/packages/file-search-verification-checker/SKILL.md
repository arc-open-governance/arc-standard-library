---
name: file-search-verification-checker
description: Use when an agent has run File Search (file-search by xejrax) and its output is about to be trusted: verifies that fd and rg were run against the intended root with the intended pattern, that negative results are real absences rather than scope or ignore-rule artifacts, and that quoted matches carry their real context. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside file-search; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: file-search
  subject-publisher: xejrax
  subject-version: 1.0.0
---

# File Search Verification Checker

File Search does two simple things with two sharp tools: it finds files by name with `fd` (for example `fd "\.rs$" /home/xrx/projects` or an exact glob with `fd -g "Cargo.toml"`) and searches file contents with `rg` (for example `rg "TODO|FIXME" /home/xrx/projects`, with context via `rg -C 3 "fn main" --type rust`). The output is a list of paths and matching lines, and it tends to be believed completely, including when it is empty. A search result is only as good as its root, its pattern, and the ignore rules in force, and none of those are visible in the result itself. This checker re-runs and re-reads before a found or not-found claim counts.

## What the subject claims

- It provides "Fast file-name and content search using `fd` and `rg` (ripgrep)", with `fd` and `rg` as the required binaries, installed on Fedora-style systems with `sudo dnf install fd-find ripgrep`.
- Name search is a pattern match: `fd "\.rs$"` finds files by regex against the path, and `fd -g "Cargo.toml"` finds files by exact glob name.
- Content search takes a regex: `rg "TODO|FIXME"` alternation, and context is available with `-C 3` and file-type restriction with `--type rust`.
- Every example roots the search at an explicit path, `/home/xrx/projects`, rather than searching from wherever the shell happens to be.

## Failure modes this checker watches

**Wrong root, confident answer.** A search run from the wrong directory, or against a sibling checkout or an old clone, returns real matches for the wrong tree. The most dangerous version is the negative claim: "there is no such file" or "nothing references X", asserted about the project when the search never covered the project. Roots must be proven, not assumed.

**Pattern semantics quietly changed.** `fd "\.rs$"` is a regex, `fd -g` is a glob, and `rg` patterns are regexes with escaping rules. A pattern written for one mode and run in another, an unescaped dot, or an alternation missing a branch narrows the search without any error message. The result is a partial answer wearing a complete answer's clothes.

**Ignore rules hiding the target.** Both `fd` and `rg` respect `.gitignore` and skip hidden files by default, and `rg` skips binary files. A config file, a generated artifact, or a dotfile directory can hold exactly the match being sought and never appear. A not-found verdict that never accounted for ignored and hidden paths is unproven.

**Stale or partial match context.** A quoted matching line can be from a commented-out block, a test fixture, a vendored copy, or a file that has since changed on disk. Reporting the match without its surrounding context, or against a tree that moved during the search, misstates what the code actually does.

**Symlink and boundary surprises.** Searches that do not follow symlinks miss content living behind a linked directory, and searches rooted too broadly sweep in dependency trees such as `node_modules`, flooding results with third-party matches that get reported as the project's own code.

**Case and encoding mismatches.** Both tools are case sensitive by default, so a search for `Config` misses `config`, and a file with unusual encoding can be classified as binary and skipped by `rg` without any notice in the output. A negative result can therefore be an artifact of letter case or encoding rather than absence, and only a control run with adjusted flags distinguishes the two.

**Result counts quoted from a truncated stream.** When output is piped, limited, or cut off by the harness, the visible tail can be mistaken for the whole result set, and a count like "three files reference this" can be off by however many scrolled away. Counts in a report must come from a count, not from eyeballing a possibly truncated list.

## Procedure

1. Recover the exact commands run: the tool (`fd` or `rg`), the pattern verbatim, every flag, and the root path argument. If the root was implicit (current directory), record what that directory was; an unrecorded root fails verification of any negative claim.
2. Confirm the root is the intended tree: check it is the project under discussion, note whether it is a git working copy, and record any `.gitignore`, `.ignore`, or `.rgignore` files in force at that root.
3. Re-run the name search with the pattern in its correct mode: regex for plain `fd`, glob only under `-g`. Compare the returned path list with the original output exactly; differences fail the run until explained.
4. Re-run the content search with the original pattern, then run a widened control search: add `--hidden` and `--no-ignore` (and `-uu` where appropriate) and compare. Any match that appears only in the widened run proves the original result was scope-limited, and any not-found claim based on it fails.
5. For each quoted match, open the file at the reported line and read the surrounding context (the equivalent of `rg -C 3`): confirm the line is live code or content, not a comment, fixture, or vendored copy, and that the file has not changed since the search (check modification time or git status).
6. Check boundary handling: confirm whether symlinks were followed and whether dependency or build directories were included. Matches reported as project code must resolve to files the project owns.
7. For a negative result, require all of the following before it counts: correct root, correct pattern mode, widened control search also empty, and at least one known-positive control (a pattern that certainly exists in the tree, such as the project's own package file name) returning a hit, proving the search machinery itself worked.
8. Confirm the binaries were the real `fd` and `rg` (not shell aliases or a fallback such as plain `grep` with different semantics) when the distinction affects the result.
9. Where the original report quotes a count, recompute it with a counting run (`rg -c` per file or `rg --count-matches`, or a line count over the `fd` output) rather than trusting the length of a displayed list that may have been truncated.
10. Run a case control for negative or surprisingly small results: repeat the content search case insensitively (`rg -i`) and note any additional matches; if the widened result changes the conclusion, the original claim must be restated with its case scope.
11. Record the working tree state alongside the verdict (branch and dirty or clean, from git where available), so a later discrepancy between the search and the tree can be attributed to edits rather than to a faulty search.

## Verdict form

`FILE-SEARCH-VERIFY: PASS` or `FILE-SEARCH-VERIFY: FAIL <mode> <evidence>` with fields: root path verified, tool and pattern (verbatim), flags, widened control run (matches added or none), quoted matches context-checked (count), negative claim controls passed (yes or no).

## Worked example

An example run: an agent searches a project with `rg "DATABASE_URL"` and reports the project never reads that variable. The checker's widened control run with `--hidden --no-ignore` finds the match inside `.github/workflows/deploy.yml` and in a gitignored local config template, both skipped by the default search. Verdict: `FILE-SEARCH-VERIFY: FAIL ignore-rules-hiding-target default run 0 matches, widened run 2 matches in hidden and ignored paths`. The not-found claim is withdrawn and restated with its real scope.

## Limits

This checker verifies searches over the tree as it stands when the check runs; files created, deleted, or edited between the original search and the check can make a correct original result look wrong, and the checker can only flag the discrepancy, not always resolve it. It cannot search content inside archives, databases, or encrypted files that `fd` and `rg` cannot read. It judges coverage and fidelity of the search, not whether the pattern the user asked for was the right question.

Finally, this checker re-runs searches rather than trusting transcripts
of them, and its control runs are read-only. Where the tree is large, the
widened control search may be slow; the checker prefers a scoped widened
run over the directories the claim actually concerns to none at all.
A claim that cannot afford its control run cannot afford its verdict.

The verdict therefore always travels with its scope: root, pattern,
flags, and control results, stated in the open. A search result quoted
without that scope is treated by this checker as an unfinished claim,
whatever the result itself says, because scope is half the result.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "file-search-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
