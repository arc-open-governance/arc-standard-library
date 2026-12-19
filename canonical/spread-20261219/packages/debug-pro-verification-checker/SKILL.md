---
name: debug-pro-verification-checker
description: Use when an agent has run Debug Pro (debug-pro by cmanfre7) and its output is about to be trusted: verifies that the 7-Step Debugging Protocol was actually followed in order, that the root cause was confirmed before the fix, and that a regression test exists which fails without the fix and passes with it. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside debug-pro; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: debug-pro
  subject-publisher: cmanfre7
  subject-version: 1.0.0
---

# Debug Pro Verification Checker

Debug Pro is a systematic debugging methodology built on a 7-Step Debugging Protocol: Reproduce, Isolate, Hypothesize, Instrument, Verify, Fix, and Regression Test. Around that protocol it supplies language specific tooling, such as `node --inspect-brk` and `console.trace` for JavaScript, `python -m pdb`, `breakpoint()`, and `python -m cProfile` for Python, LLDB for Swift, `git bisect` for narrowing a regression to one commit, and a table of common error patterns. A debugging session can easily end with a change that makes the symptom disappear for the wrong reason, so this checker verifies the protocol was followed and the fix is proven, not just plausible.

## What the subject claims

- Step 1, Reproduce: "Get it to fail consistently. Document exact steps, inputs, and environment" before any diagnosis begins.
- Step 2, Isolate: narrow scope by commenting out code, binary search, or checking recent commits with `git bisect` (`git bisect start`, `git bisect bad`, `git bisect good abc1234`, `git bisect reset`).
- Step 5, Verify: "Confirm root cause. If hypothesis was wrong, return to step 3", so the fix in step 6 is applied only after the hypothesis survives instrumentation.
- Step 6, Fix: "Apply the minimal correct fix. Resist the urge to refactor while debugging."
- Step 7, Regression Test: "Write a test that catches this bug. Verify it passes", closing the loop so the same bug cannot return silently.

## Failure modes this checker watches

**Fix before reproduction.** The agent patches the first suspicious line without a documented, repeatable failure. If the original bug was intermittent or environment specific, the patch is untestable and the session's "fixed" claim rests on the symptom not happening to recur during a short check.

**Hypothesis stated as root cause.** A theory formed at step 3 gets reported as the cause without step 4 instrumentation (targeted logging, breakpoints, assertions) or step 5 confirmation. The resulting fix treats a guess, and the real cause remains in the code.

**Symptom fix from the error pattern table.** The subject's table maps errors such as `Cannot read property of undefined`, `ENOENT`, and `Connection refused` to likely causes and fixes. Applying the table's fix (add optional chaining, check the port) without isolating why this instance happened can mask a wrong data shape or a dead upstream service behind a defensive patch.

**Bisect without a reliable test.** `git bisect` is only as good as the good/bad judgment at each checkout. If the agent marks commits by eyeballing code instead of running the reproduction, the bisect converges confidently on the wrong commit, and the fix is aimed at an innocent change.

**Scope creep in the fix.** Step 6 demands the minimal correct fix. A debugging diff that also refactors, renames, or reformats nearby code makes review harder and can introduce a second bug that the regression test, written for the first bug, cannot see.

**Missing or vacuous regression test.** The session ends at step 6, or the step 7 test is written so loosely that it passes on the broken code too. Without a test that demonstrably fails before the fix and passes after, nothing prevents the bug's return.

## Procedure

1. Read the session record and confirm a reproduction exists: exact steps, inputs, and environment, plus evidence the failure occurred consistently before any code changed. Refuse a PASS without it.
2. Check the isolation evidence. If `git bisect` was used, confirm each step was judged by running the reproduction, and that `git bisect reset` closed the session. If code was commented out or binary searched, confirm the narrowed scope is named.
3. Find the stated hypothesis and the instrumentation that tested it (log lines, breakpoint output, profiler data from tools such as `cProfile` or `console.trace`). Confirm the record shows the hypothesis confirmed, or honestly returned to step 3 when it failed.
4. Diff the fix. Confirm it is minimal and touches only what the confirmed root cause requires, with no unrelated refactoring mixed in.
5. Locate the regression test. Run it against the fixed code and confirm it passes; then revert the fix in a scratch copy or stash, run the test again, and confirm it fails. A test that passes both ways does not count.
6. Confirm the original reproduction from step 1 now passes end to end, in the environment where it originally failed where that is reproducible.
7. If a quick diagnostic command informed the diagnosis (`lsof -i :PORT`, `curl -v`, `dig`, `df -h`), confirm its actual output is in the record rather than assumed.

## Verdict form

`DEBUG-PRO-VERIFY: PASS` or `DEBUG-PRO-VERIFY: FAIL <mode> <evidence>` with fields: reproduction documented, isolation method, hypothesis confirmed by, fix diff size, regression test fails-without-fix (yes/no).

## Worked example

In an example run, an agent debugging an intermittent `ENOENT` adds a directory creation call and reports the bug fixed after one successful run. The checker asks for the step 1 reproduction and finds none, then asks for the regression test and finds it passes on the pre-fix code as well, because it never exercised the missing directory path. The verdict is FAIL missing-regression-test with the test result as evidence, and the session returns to step 1 to build a reproduction that fails reliably.

## Limits

This checker cannot prove a root cause is the only cause; a confirmed hypothesis and a passing regression test still leave room for a second, rarer trigger. It cannot reproduce environment specific failures it has no access to, such as a production only network fault, and it cannot judge whether a minimal fix is also the best long term design, only that it is minimal and proven against the reported bug.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "debug-pro-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
