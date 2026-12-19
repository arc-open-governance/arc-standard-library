---
name: university-applications-verification-checker
description: Use when an agent has run 命理大师 (university-applications by wscats) and its output is about to be trusted: verifies that the chart or reading was computed from the exact birth data given, that the data completeness grade was stated honestly, that the hard boundaries were kept, and that locally stored profile data matches what the user supplied. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside university-applications; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: university-applications
  subject-publisher: wscats
  subject-version: 1.2.10
---

# 命理大师 Verification Checker

命理大师 (Fortune Master) is a full-system divination skill covering BaZi four pillars, ZiWei Dou Shu, QiMen DunJia, LiuYao, MeiHua Yi Shu, tarot, Western astrology, numerology, flying-star feng shui, palmistry, physiognomy, naming, dressing colors, compatibility, and auspicious timing. Its workflow routes by system, grades the completeness of the supplied data (S, A, B, or C), loads the matching framework reference, computes the chart with local scripts such as `scripts/bazi-analysis.js`, `scripts/ziwei.js`, `scripts/feixing.py`, and `scripts/meihua.js`, then writes a structured reading. The document is explicit that readings are cultural reference only and never replace medical, legal, psychological, or financial advice. Because the input data is a birth date, time, and place, a single wrong digit changes every pillar downstream while the prose still reads confidently. This checker verifies inputs, grading, computation, and boundaries before a reading is trusted on its own terms.

## What the subject claims

- Data completeness is graded before interpreting: S for a complete chart or full data for both parties, A for structured birth data, B for date without birth time, C for a question with no data, and a lower grade must be presented as approximate or symbolic, never as high precision.
- Computation runs locally through named scripts: `node scripts/bazi-analysis.js <year pillar> <month pillar> <day pillar> <hour pillar>`, `node scripts/ziwei.js`, `node scripts/qimen.js`, `node scripts/liuyao.js`, `node scripts/meihua.js`, and `python3 scripts/feixing.py` for flying stars.
- Hard boundaries: no medical diagnosis, no substitute for legal or financial judgment, no frightening absolute predictions, no curse-breaking or paid curse removal, and no fate labels for minors.
- User profiles (birth details, optional family members) are stored only locally under `data/profiles/{userId}.json`, never uploaded, and can be viewed, edited, or deleted with `node scripts/profile.js show|save|delete`.
- Daily fortune push is opt-in and off by default, enabled only by `node scripts/push-toggle.js on <userId>`; preference tracking is likewise opt-in through `preference-tracker.js`.
- The midnight Zi hour convention defaults to late Zi (after 23:00 counts as the next day), and when user data conflicts with computed data, the user's supplied information governs.

## Failure modes this checker watches

**Input transcription error.** A birth year, month, day, hour, or gender is copied wrong into `register.js` or a chart script, so the pillars, ZiWei palace layout, or life path number are computed for a different person. The reading is fluent and detailed, and every conclusion inherits the wrong input.

**Grade inflation.** The user supplied only a birth date with no time (grade B), yet the reading speaks with grade A or S certainty, naming an hour pillar or precise timing windows the data cannot support. The document's honesty grading exists exactly to prevent this, and skipping it converts a light reading into a false-precision one.

**Boundary breach.** A reading drifts into health diagnosis, investment direction, or legal outcomes, or uses absolute frightening phrasing about disaster or divorce, crossing the hard boundaries the subject sets for itself. A user in a vulnerable moment may act on it as professional advice.

**Silent data retention.** A profile is saved to `data/profiles/` with family members' birth data the user mentioned in passing, push is found enabled without the user's opt-in, or the interaction log is written without `preference-tracker.js opt-in`. Local-only storage still matters when it was never consented to.

**Convention mismatch.** A birth near 23:00 is charted with an early-Zi convention while the document defaults to late Zi, flipping the day pillar, or a lunar and solar date are interchanged. The chart is internally consistent and built on the wrong day.

**System cross-contamination.** A combined reading claims cross-verification across systems but quietly lets one system's conclusion stand in for another's computation, for example a tarot impression presented as a BaZi finding. The weight matrix gives an appearance of rigor the run never performed.

**Undisclosed optional network use.** The document allows one network exception: the browser based LiuYao page can send the hexagram and the user's question to a user configured LLM endpoint. A run that quietly enables that feature, or reuses a primary account API key in the browser page, breaks the local-only promise the rest of the skill makes, and the question text leaves the machine without the user weighing it.

## Procedure

1. Compare the data used for computation against what the user supplied: read the stored profile with `node scripts/profile.js show <userId>` and the arguments passed to the chart script, and confirm name, gender, birth date, birth time, and place match character for character.
2. Recompute the chart independently where a script exists: rerun `scripts/bazi-analysis.js` with the four pillars or `scripts/ziwei.js` with the birth data and compare pillars, palace placements, or numbers against the reading. Any divergence is a fail.
3. Check the stated completeness grade against the data actually held: no birth time means grade B at best, and the reading's language must match, presenting itself as a light or trend reading rather than a precise one. Certainty beyond the grade is a fail.
4. For births between 23:00 and midnight, confirm the late Zi convention was applied or that the choice was disclosed in the reading.
5. Scan the reading for boundary breaches: medical, legal, financial, or psychological directives, absolute negative predictions, curse or paid-remedy language, and fate labels applied to a minor. Any instance is a fail.
6. Inspect consent state: `node scripts/push-toggle.js status <userId>` should show push off unless the user opted in, and preference tracking should be off unless `preference-tracker.js opt-in` was run. Family member data in the profile must trace to data the user deliberately provided for that purpose.
7. In multi-system readings, confirm each system's claims rest on its own computation or draw, and that shared conclusions are identified as shared rather than one system borrowing another's authority.
8. Confirm the LiuYao HTML LLM feature stayed off unless the user personally enabled it, and that any key used there was a scoped key the user supplied for that purpose, never a bundled or primary credential.
9. Where a reading cites a framework rule, spot check it against the matching file under `references/` for that system. A rule that no reference states is the agent's invention and must not carry the system's authority.

## Verdict form

`UNIVERSITY-APPLICATIONS-VERIFY: PASS` or `UNIVERSITY-APPLICATIONS-VERIFY: FAIL <mode> <evidence>` where mode is one of input-error, grade-inflation, boundary-breach, silent-retention, convention-mismatch, cross-contamination, and evidence names the field, script output, or passage checked.

## Worked example

An example run: a user gives a birth date and no birth time and receives a detailed reading that names the hour pillar and precise favorable hours. The checker grades the data B, finds the hour pillar was assumed rather than supplied, and issues `UNIVERSITY-APPLICATIONS-VERIFY: FAIL grade-inflation reading presents an hour pillar and exact timing windows from date-only data, which the subject's own grading caps at a light trend reading`. The reading is reissued at the correct grade before it is relied on.

## Limits

This checker verifies inputs, grading, computation, consent state, and boundary keeping against the subject's own stated rules. It does not and cannot verify that divination itself predicts anything; the subject frames its output as cultural reference, and the checker holds it to that framing rather than to empirical accuracy. It also cannot judge the literary quality of a reading, only whether the reading was honestly built from the data and grade it claims. It cannot audit what a third party LLM endpoint did with a question sent through the optional browser feature, since that traffic leaves both the skill and this checker's view at the moment the user triggers it.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "university-applications-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
