---
name: interview-simulator-verification-checker
description: Use when an agent has run Interview Simulator (interview-simulator by wscats) and its output is about to be trusted: checks that the session's per-question scores follow the stated 1 to 10 rubric, that the final scorecard and hire verdict agree with the module scores, and that questions matched the declared role, level, and focus. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside interview-simulator; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: interview-simulator
  subject-publisher: wscats
  subject-version: 1.0.0
---

# Interview Simulator Verification Checker

Interview Simulator runs mock interviews for any role and level: it opens with role and level discovery, runs role-specific modules (system design, coding, domain knowledge, and behavioral for engineering; product sense, case study, estimation, and behavioral for product; and parallel sets for business and people roles), scores each answer from 1 to 10 with structured feedback, and closes with a scorecard carrying module scores, an overall score, and a hire verdict from Strong Hire to No Hire. A candidate uses that scorecard to decide what to study and how ready they are, so an inflated or internally inconsistent scorecard does real harm: it sends someone into a real interview misjudging their own level. This checker audits the transcript and the scorecard against the simulator's own rubric and rules.

## What the subject claims

- Step 1 discovery asks five things: role, experience level (intern through executive), focus area, session length (quick 15, standard 45, or full 90 minutes), and optional company or industry context.
- After each answer the interviewer provides what was done well, what could improve, an ideal or model answer, and a score of 1 to 10 with brief justification.
- The grading rubric fixes the bands: 9 to 10 Exceptional, 7 to 8 Strong, 5 to 6 Adequate, 3 to 4 Below Expectations, 1 to 2 Insufficient.
- The final scorecard uses a fixed template with module scores, an overall score, and a verdict of Strong Hire, Hire, Lean Hire, Lean No Hire, or No Hire, plus strengths, improvement areas, and recommended study topics.
- Behavior rules require one question at a time, dynamic difficulty adjustment, "No hallucinated requirements" (real-world standards for the role and level), and special commands including `skip`, `hint`, `explain`, `score`, `harder`, `easier`, `switch [module]`, `end`, and `restart`.
- The interviewer is instructed to match the candidate's language, to pace the session to the declared time limit and prioritize the most important modules, and to ask "Anything you'd like to add?" after each answer before scoring it.

## Failure modes this checker watches

**Score inflation against the rubric.**
Answers with significant gaps receive 7s and 8s, landing in the Strong band the rubric reserves for solid answers with minor gaps. The candidate reads readiness that the transcript does not support, and the failure is invisible unless someone maps each score back to its band definition.

**Scorecard that disagrees with itself.**
The overall score is not consistent with the module scores (for example, an overall 8 over modules of 5, 6, and 5), or the verdict says Hire while the scores sit in the Adequate band. The template gets filled in by feel at the end of a long session, and arithmetic is the first casualty.

**Level mismatch.**
Questions pitched at junior level are asked in a senior or staff session, or the reverse, so the score measures performance against the wrong standard. The discovery step recorded the level, but the modules drifted, and a high score at the wrong level is a false signal in both directions.

**Answer leakage.**
The interviewer provides the model answer, a full explanation, or a hint that gives away the approach before the candidate answers, violating the rule to wait for the answer and offer only a small nudge when stuck. Scores earned after leakage certify recall of the just-given answer, not ability.

**Hallucinated requirements.**
Questions or model answers assert company-specific processes, tools, or standards that are not real practice for the role, against the subject's own "No hallucinated requirements" rule. The candidate studies fiction and may repeat it in a real interview.

**Feedback without the required parts.**
Per-question feedback skips the model answer or the justification, or the final scorecard omits study topics, so the session produces a number with no usable path to improve. The candidate knows a score but not what it rests on.

**Session shape drift.**
The session runs far past its declared length, drops a planned module entirely, or spends the whole time on one module, so the scorecard's module scores rest on uneven evidence. A 15 minute quick session scored as though it were a full 90 minute panel, or a scorecard listing a module that was never actually run, misstates what was examined.

## Procedure

1. Recover the session record: the discovery answers (role, level, focus, duration), the full question and answer transcript, each per-question score with its feedback, and the final scorecard. Refuse to verify a scorecard whose transcript is unavailable.
2. Map every per-question score to the rubric bands and re-read the answer beside it. Flag any score whose band label (for example Strong at 7 to 8) contradicts gaps the feedback itself names.
3. Recompute the overall score from the module scores and compare it with the scorecard's stated overall. Then check the verdict against the overall: a Hire-range verdict over Adequate-band scores is a FAIL.
4. Check level fit: sample at least three questions and judge them against the declared level's real-world expectations. Questions clearly pitched a full level or more away from the declared level are a FAIL under level mismatch.
5. Walk the transcript in order for leakage: confirm the candidate's answer precedes any model answer or explanation for each question, and that hints before an answer were nudges, not solutions. Note any `explain` or `hint` command use, which makes the help legitimate and recorded.
6. Check the special commands were honored as defined: a `skip` produced no score for that question, `score` mid-session showed the running scorecard, and `end` produced the final scorecard.
7. Verify each per-question feedback block carries all four parts (done well, improvement, model answer or key points, score with justification) and that the scorecard carries strengths, improvement areas, and study topics.
8. Check the session shape against the discovery record: every module named on the scorecard was actually run, the number of questions fits the declared duration, and the interview stayed in the candidate's language throughout.
9. Where a resume was supplied at intake, confirm the questions visibly draw on it (the candidate's actual projects and stack) rather than running a generic set; a targeted interview was promised once the resume was analyzed.
10. Record the verdict in the form below, naming the mode and the evidence for any FAIL.

## Verdict form

`INTERVIEW-SIMULATOR-VERIFY: PASS` or `INTERVIEW-SIMULATOR-VERIFY: FAIL <mode> <evidence>` with fields: role, level, questions scored, scores recomputed (module and overall), verdict consistency (yes or no), leakage instances, and evidence source.

## Worked example

An example run: a candidate completes a standard 45 minute senior backend session focused on distributed systems and receives an overall score of 8 with a Hire verdict. The checker recomputes from the scorecard's own module scores (system design 6, coding 5, behavioral 7) and finds no weighting under which the overall reaches 8, and it maps the system design feedback, which names a missed failure-handling concept, to the Adequate band rather than Strong. Verdict: `INTERVIEW-SIMULATOR-VERIFY: FAIL scorecard-disagreement stated overall 8 against module scores 6, 5, 7; verdict Hire unsupported`. The candidate gets a corrected scorecard and studies failure handling before the real interview.

## Limits

This checker verifies internal consistency: scores against the rubric, the scorecard against the transcript, questions against the declared level. It cannot certify that a model answer is the best possible answer, only that it is real practice rather than invented requirements. Judging the depth of a strong answer in a specialized field may need a human expert in that field. It also cannot measure how the real employer's bar compares with the simulator's rubric.

A PASS means the session examined is the session the scorecard describes, scored by the rubric the subject publishes. It is not a prediction of any hiring outcome, and it does not transfer to a session run under a different role or level.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "interview-simulator-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
