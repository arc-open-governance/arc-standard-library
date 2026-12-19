---
name: find-skill-verification-checker
description: Use when an agent has run Find Skill (find-skill by breckengan) and its output is about to be trusted: verifies that the skills presented actually came from a real `npx skills find` search for the user's need, that install commands and skills.sh links match the search output, and that any install used the documented global command. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside find-skill; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: find-skill
  subject-publisher: breckengan
  subject-version: 1.0.0
---

# Find Skill Verification Checker

Find Skill helps a user discover and install agent skills from the open skills ecosystem. The workflow is four steps: understand the need, search with `npx skills find [query]`, present the matching skills with their install commands and skills.sh links, and, if the user agrees, install with `npx skills add <owner/repo@skill> -g -y`. A recommendation is a small thing with a long tail, because an installed skill gains the agent's trust and tool access on every later run. A recommendation invented from memory, or an install command with a mistyped package name, puts unvetted code into that position. This checker grounds each recommendation in the actual search output before anything is installed.

The checker grounds every claim in the session's own record: the queries run, the output returned, the commands executed.
Memory, however confident, is not a search result.
If the record cannot show where a recommendation came from, the recommendation does not stand.

## What the subject claims

- The Skills CLI is `npx skills`, with `find` for search, `add` for install, `check` for updates, and `update` for updating all installed skills.
- Search results arrive in a specific form: an install line `npx skills add <owner/repo@skill>` plus a skills.sh URL under the result.
- Presentation to the user should carry three things: the skill name and what it does, the install command, and a link to learn more at skills.sh.
- Installation on the user's behalf uses `npx skills add <owner/repo@skill> -g -y`, where `-g` installs globally at user level and `-y` skips confirmation prompts.
- When nothing is found, the honest path is to say so, offer direct help, and suggest `npx skills init` for creating a new skill.

## Failure modes this checker watches

**Recommendation without a search.** Presenting a skill from the agent's own memory, complete with a plausible package name and link, without ever running `npx skills find`. If the package does not exist, the user hits a dead end; if a similarly named package does exist, the user may install a stranger's code under a trusted name.

**Install command that does not match the result.** The package string is the identity of the skill. One altered segment in `owner/repo@skill` installs a different package than the one the search returned and the user approved, and the difference is easy to miss in a long command.

**Description inflated beyond the source.** The skill's summary in search output and on skills.sh is the evidence base. A presentation that upgrades a narrow utility into a broad capability sets the user up to rely on behavior the skill never claimed.

**Install scope or consent drift.** Installing without the user's go-ahead, installing locally when the documented flow is global with `-g`, or letting `-y` stand in for consent the user never gave, all change what lands on the machine beyond what was agreed.

**False empty result.** Reporting that no skill exists after one weak query, when the document's own tips say to try alternative terms, sends the user away from a capability that a second search would have found, or toward building what already exists.

## Procedure

1. Recover the user's stated need and the exact `npx skills find` queries that were run. If no search ran, fail the run before looking at the recommendations.
2. Match every recommended skill against the raw search output: name, package string, and skills.sh URL must each appear there character for character.
3. Compare the description given to the user against the search result and the skills.sh page summary. Flag any capability claimed in the presentation that neither source states.
4. If an install happened, compare the executed command against the documented form and the approved package string, and confirm the user's agreement appears in the conversation before the install ran.
5. Confirm the installed skill is actually present afterward (the CLI's own listing or the expected install location), rather than trusting the command's exit line alone.
6. If the outcome was "no skills found," confirm at least one alternative-term search was tried before that conclusion was reported, per the document's search tips.
7. Check the query itself against the need: a search for a single generic word when the need had a domain and a task (the document's own example pairs, like "react performance") means the search was weaker than the brief the user gave.
8. If `npx skills check` or `npx skills update` output was reported, confirm it came from an actual run in this session and names the installed skills it describes.
9. Confirm the user was shown the skills.sh link for each presented skill, so they had a route to inspect it themselves before deciding.
10. Where several skills matched, confirm the presentation did not silently drop candidates that the search returned ahead of the one recommended.

## Verdict form

`FIND-SKILL-VERIFY: PASS` or `FIND-SKILL-VERIFY: FAIL <mode> <evidence>`, with fields: user need, queries run, skills presented, packages matched to search output, install command, user consent on record.

## Worked example

An example run answers a request for help with changelog generation by recommending a skill and giving its install command.
The checker looks for the search behind it and finds none in the session.
The package string was composed from memory, and its skills.sh link returns no such skill.
The verdict is FAIL recommendation-without-search, with the dead link as evidence.
A real `npx skills find changelog` run then surfaces two actual candidates, which are presented with their genuine install lines.

## Limits

This checker verifies that recommendations and installs trace to real search output.
It does not vet the recommended skill's code, safety, or quality, which is a separate examination.
It cannot see searches run in a different session or tool.
Skills.sh listings change over time, so a package verified today is verified as of today.
It also cannot judge fit beyond the stated need; a real skill can still be the wrong skill for the user's actual workflow.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "find-skill-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
