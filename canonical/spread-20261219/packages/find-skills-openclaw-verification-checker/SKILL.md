---
name: find-skills-openclaw-verification-checker
description: Use when an agent has run Find Skills (openclaw-find-skills by isainazar) and its output is about to be trusted: verifies that recommended skills actually appeared in the Skills CLI search results for the query used, that install commands name the real package and skills.sh page, and that anything installed with the global auto-confirm flags is what the user agreed to install. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside openclaw-find-skills; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: openclaw-find-skills
  subject-publisher: isainazar
  subject-version: 1.0.0
---

# Find Skills Verification Checker

Find Skills discovers and installs skills from the open agent skills ecosystem through the Skills CLI. The agent works out what the user needs, searches with `npx skills find [query]`, presents options with their install commands and skills.sh links, and on agreement installs with `npx skills add <owner/repo@skill> -g -y`; `npx skills check` and `npx skills update` cover updates, and `npx skills init` starts a custom skill when nothing fits. Installing a skill extends what an agent will do and run, so a recommendation that was never in the search results, a mistyped package name, or an install the user never actually agreed to is a supply chain problem wearing a helpful face. This checker re-runs the search and reads the install record before any recommendation counts.

## What the subject claims

- `npx skills find [query]` searches for skills, `npx skills add <package>` installs one, and `npx skills check` and `npx skills update` handle updates.
- Search results arrive in the form `vercel-labs/agent-skills@vercel-react-best-practices` with a matching `https://skills.sh/...` page for each result.
- Presenting an option should include "the skill name and what it does," the install command, and a link to learn more at skills.sh.
- Installation for the user runs as `npx skills add <owner/repo@skill> -g -y`, global and auto-confirmed.
- When nothing is found, the skill says to acknowledge that, offer direct help, and suggest `npx skills init` for a custom skill rather than inventing a result.

## Failure modes this checker watches

### Recommended skill never in the results
A plausible sounding skill is presented that the search never returned, with a package name assembled from a familiar owner and a likely skill name. The user installs something unvetted, or nothing real, based on a recommendation that has no source.

### Package or link mismatch
The install command names a different owner, repo, or skill than the result block it claims to come from, or the skills.sh link points at another skill's page. A single character difference can install a lookalike package.

### Relevance overstated
A result that loosely matches one keyword is presented as the answer to the user's specific task, without its actual description supporting that claim. The user extends their agent for a job the skill does not do.

### Install without real agreement
The `-g -y` flags install globally with no confirmation prompt, so if the agent proceeds on a vague "sounds good" or on its own judgment, code lands on the machine with no moment where the user saw the exact package. The flags remove the last checkpoint, which makes the presentation step the only real gate.

### Empty result reported as a find
The search returns nothing relevant, but instead of the documented acknowledgement and the `npx skills init` suggestion, the agent presents the nearest unrelated result as a match. The user's need is marked solved while it is not.

## Procedure

1. Record the user's stated need, the exact query or queries run with `npx skills find`, and the raw results returned. Refuse to verify recommendations whose query is unknown.
2. Re-run `npx skills find` with the same query and compare the result list package by package against what was presented.
3. For each recommended skill, confirm the package string (`owner/repo@skill`) and the skills.sh link match a result block exactly, character for character.
4. Read the skill's own description at its skills.sh page or result entry and check the claim made to the user ("what it does") against that description, not against the user's hope.
5. If an install ran, confirm the exact command, including the `-g -y` flags, names the package the user agreed to, and confirm the agreement in the conversation named that package.
6. After installation, list or check the installed skills (`npx skills check` or the install output) and confirm the installed name and source match the agreed package.
7. If the search returned no relevant result, confirm the output acknowledged that plainly and offered direct help or `npx skills init`, rather than presenting an unrelated skill as a match.

## Verdict form

`OPENCLAW-FIND-SKILLS-VERIFY: PASS` or `OPENCLAW-FIND-SKILLS-VERIFY: FAIL <mode> <evidence>`, with fields: queries run, results returned, recommendations checked, package mismatches found, installs verified against agreement.

## Worked example

An example run: a user asks for help reviewing pull requests, and the agent recommends a "pr-review-pro" skill with an install command under a well known owner's repo. The checker re-runs `npx skills find pr review` and finds three results, none of them the recommended package, and the skills.sh link in the recommendation returns a different skill's page. Verdict: FAIL recommended-skill-not-in-results, evidence naming the actual result list and the unmatched package string.

## Limits

This checker verifies provenance: that a recommendation came from a real search result and that the install matched the agreement. It cannot judge the quality, safety, or maintenance of a skill that genuinely appears in the results; that needs a separate vetting pass over the skill's own files. Search results change over time as the ecosystem grows, so a result absent at check time may have existed earlier, and the checker reports the re-run time with its evidence.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "find-skills-openclaw-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
