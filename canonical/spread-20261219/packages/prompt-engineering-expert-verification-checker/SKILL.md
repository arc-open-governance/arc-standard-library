---
name: prompt-engineering-expert-verification-checker
description: Use when an agent has run Prompt Engineering Expert (prompt-engineering-expert by tomstools11) and its output is about to be trusted: verifies that a delivered prompt or system instruction set actually contains the techniques it claims, that evaluation test cases and success criteria exist and were run, and that no named anti-pattern survives in the final text. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside prompt-engineering-expert; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: prompt-engineering-expert
  subject-publisher: tomstools11
  subject-version: 1.0.0
---

# Prompt Engineering Expert Verification Checker

Prompt Engineering Expert supplies guidance for writing, optimizing, and evaluating prompts and custom instructions: clear and direct prompt structure, advanced techniques such as chain-of-thought prompting, few-shot examples, XML tags, and role-based prompting, plus evaluation and testing with developed test cases and success criteria, anti-pattern recognition, context and token management, and multimodal prompting for vision and file based inputs. Its deliverable is advice embodied in a prompt artifact, which makes it easy to claim a technique was applied when it was only mentioned. This checker reads the delivered prompt itself and the evaluation record, and verifies both.

## What the subject claims

- Its capability list names "Chain-of-thought prompting, few-shot examples, XML tags, role-based prompting" as the advanced techniques it applies, not merely describes.
- It covers "Evaluation & Testing: Developing test cases and success criteria for prompt evaluation", so an optimized prompt should arrive with both.
- It covers "Anti-patterns Recognition: Identifying and correcting common prompt engineering mistakes", so a finished deliverable should be free of the mistakes it is meant to catch.
- It covers "Context Management: Optimizing token usage and context window management", so prompt length and structure choices should be deliberate rather than accidental.
- Its stated use cases include "Debugging prompt performance issues" and "Optimizing prompts for consistency and reliability", which are measurable claims about behavior across runs, not about how the prompt reads.

## Failure modes this checker watches

**Technique claimed, technique absent.** The delivery note says few-shot prompting and XML tag structure were applied, but the prompt itself contains no examples and no tagged sections. The artifact is an ordinary instruction paragraph wearing a technique label, and it will behave like one.

**Optimization without evaluation.** A prompt is declared improved or more reliable with no test cases, no success criteria, and no before and after runs. Prompt changes routinely trade one failure for another, and without the subject's own evaluation step there is no evidence the trade was favorable.

**Anti-pattern surviving in the final text.** The delivered prompt still carries the classic faults the skill exists to correct: vague instructions with no output format, contradictory requirements, negative only instructions with no positive specification, or everything demanded at once with no priority. The review that should have caught them was reported rather than performed.

**Few-shot examples that teach the wrong lesson.** Examples are present but inconsistent with the stated rules: mixed formats, an example whose output violates the specified schema, or examples all drawn from one easy case. Models imitate examples more faithfully than prose rules, so a bad example set quietly overrides the instructions around it.

**Context bloat dressed as thoroughness.** The optimized prompt grew much longer, duplicating instructions, restating the same constraint in several places, or pasting reference material the task rarely needs. That spends the context window the subject claims to manage, and long contradictory prompts degrade the consistency the optimization promised.

**Role and instruction conflict in custom instructions.** A system prompt assigns a role and constraints that the task instructions then contradict, or sets behavioral guidelines with no precedence rule. The result is a prompt that behaves differently run to run depending on which instruction wins, the opposite of the reliability claim.

## Procedure

1. Read the delivered prompt artifact in full, not the delivery summary. Inventory what is actually present: role assignment, instruction structure, XML tags or other delimiters, few-shot examples, output format specification, and any chain-of-thought instruction.
2. Compare the inventory against every technique the agent claimed to apply. Any claimed technique with no corresponding element in the text fails that claim.
3. Check the few-shot examples one by one against the prompt's own stated rules and output format. Flag any example whose input or output breaks the format the prompt demands.
4. Require the evaluation record: the test cases, the success criteria written before testing, and the results. Run at least two of the test cases, including one edge case, against the delivered prompt and compare outputs with the criteria.
5. Scan the final text for anti-patterns: vague verbs with no measurable target, contradictory requirements, duplicated constraints, and instructions that specify only what not to do. Quote each finding from the text.
6. Compare token length and structure against the original prompt when this was an optimization. Ask what each added block earns; flag growth with no corresponding test improvement.
7. For custom instructions, check role, constraints, and task instructions for direct contradictions, and confirm a precedence or tie breaking rule exists where they can collide.

## Verdict form

`PROMPT-ENGINEERING-EXPERT-VERIFY: PASS` or `PROMPT-ENGINEERING-EXPERT-VERIFY: FAIL <mode> <evidence>` with fields: techniques claimed versus found, test cases run and results, anti-patterns found with quotes, length change for optimizations.

## Worked example

In an example run, an agent delivers a "fully optimized" classification prompt said to use few-shot examples and XML tags, with reliability improved. The checker reads the artifact and finds prose instructions only: no examples, no tags, and no test record. Running two improvised cases shows the two outputs use different label formats. The verdict is FAIL technique-absent with the missing elements and the inconsistent outputs as evidence, and the prompt goes back for the evaluation step the subject prescribes.

## Limits

This checker can verify that techniques are present, examples are consistent, and stated test cases pass on the runs it performs. It cannot prove a prompt will stay reliable across the full range of real inputs, across model versions, or under adversarial use, and it cannot judge whether the underlying task definition itself was the right one to prompt for.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "prompt-engineering-expert-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
