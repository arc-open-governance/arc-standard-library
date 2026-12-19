---
name: resume-assistant-verification-checker
description: Use when an agent has run Resume Assistant (resume-assistant by wscats) and its output is about to be trusted: checks that a polished or customized resume invents no experience, that the 100 point score adds up across its five dimensions, that claimed keyword and match gains are real, and that exported files match the approved content. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside resume-assistant; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: resume-assistant
  subject-publisher: wscats
  subject-version: 1.0.6
---

# Resume Assistant Verification Checker

Resume Assistant works a resume through four commands: `/resume polish` runs a 40+ item checklist across 8 categories and returns a fully improved resume, `/resume customize` tailors the resume to a job description with gap analysis and keyword coverage reporting, `/resume score` grades the resume on a 100 point scale across five dimensions, and `/resume export` converts it to Word, Markdown, HTML, LaTeX, or PDF using one of four templates (professional, modern, minimal, academic). The stakes are unusually concrete: the polished document goes to real employers under the candidate's name, so an invented achievement is a false statement by the candidate, and an inflated score or match percentage sends someone into an application with a false read on their chances. This checker audits the output against the candidate's original resume and the job description, which are the only sources of truth.

## What the subject claims

- `/resume polish` runs a "40+ item checklist" across 8 categories (contact, summary, experience, education, skills, grammar, formatting, ATS) and returns per-item pass, fail, or warning results plus a change summary ranked Critical, Major, Minor, Suggestion.
- `/resume score` uses fixed dimension weights: Content Quality 30, Structure and Formatting 25, Language and Grammar 20, ATS Optimization 15, Impact and Impression 10, with a grade scale from A+ (95-100) down to F (below 60).
- `/resume customize` produces a gap analysis matrix mapping every job requirement to the resume, plus a "Keyword coverage report: before vs. after" and a match improvement (the worked example shows "Current Match: 62% → After Optimization: 89%").
- `/resume export` produces a self-contained HTML file with embedded CSS, a complete compilable LaTeX file with XeLaTeX and CJK support, and print-optimized PDF output at A4 dimensions.
- Input is bounded by configuration: `max_resume_length` of 10,000 characters, languages `en` and `zh`, and the five named export formats.
- The recommended workflow is ordered (score, polish, customize, export, then score again to verify improvement), and the four export templates are each tied to an audience: professional for finance and law, modern for tech and startups, minimal for senior professionals, academic for faculty and PhD applications.

## Failure modes this checker watches

**Invented experience.**
Polishing strengthens language, and the line between strengthening and fabricating is where this skill can do real damage: quantified results the candidate never reported ("increased sales 30%"), tools never listed, employers or dates that shifted. The candidate signs the result, so an invention the checker misses becomes the candidate's misrepresentation.

**Score arithmetic that does not add up.**
The five dimension scores are stated, but the total is not their sum, or the letter grade does not match the grade scale for the total (for example a B at 74, which the scale places at C). A wrong total distorts the candidate's read on every improvement decision that follows.

**Match percentage without evidence.**
Customize reports a jump in match or keyword coverage, but the after version does not actually contain the claimed keywords, or contains them stuffed into a skills line in ways no honest reading supports. The percentage is a computed-looking number with no computation behind it.

**Checklist theater.**
The polish report marks items pass that the output itself violates: "quantified achievements" checked while bullets remain unquantified, or ATS items passed while nonstandard section headings remain. The 40+ item list becomes decoration rather than examination.

**Export drift.**
The exported file's content differs from the approved resume text: a template drops a section, the LaTeX fails to compile, the HTML references external assets despite the self-contained claim, or the PDF pagination clips content. The candidate sends a file nobody actually reviewed.

**Silent truncation.**
Input near or above the 10,000 character limit is processed partially, so the tail of the resume (often education or earlier roles) is polished, scored, or exported as though it never existed.

**Template and language mismatch.**
The export uses a template unsuited to the target (a modern template with emoji icons sent to a law firm), or a Chinese resume is exported without the CJK support the LaTeX path promises, producing broken glyphs. The content was verified and the presentation quietly undermines it, in a file the candidate may never open before sending.

## Procedure

1. Obtain the three sources of truth: the candidate's original resume text, the target job description if customize ran, and the assistant's full output for each command used. Refuse to verify a polished resume without the original.
2. Diff the polished or customized resume against the original, statement by statement. Every employer, title, date, credential, and number in the output must trace to the original or to a change the candidate explicitly supplied. Any untraceable fact is a FAIL under invented experience.
3. Recompute the score: add the five dimension scores and compare with the stated total, then map the total to the grade scale (A+ at 95-100 through F below 60) and compare with the stated grade.
4. For customize output, rebuild the keyword coverage claim: extract the job description's named skills and requirements, count how many appear in the before and after resumes, and compare both counts and the implied match change against the reported figures.
5. Sample the polish checklist: pick at least five items marked pass and test each against the output text directly. A pass contradicted by the output is a FAIL under checklist theater, and one contradiction justifies sampling the rest.
6. For exports, open the produced file: confirm every section of the approved text is present, confirm HTML has no external asset references, confirm the LaTeX source is complete (preamble through document end), and confirm the PDF page count and visible content cover the full resume.
7. Check input length against the 10,000 character limit and confirm the output covers the resume's final section, not only its opening.
8. Confirm the workflow's closing step happened or was offered: after polish and customize, a rescore on the same rubric is the subject's own verification loop, and a claimed improvement with no rescore is an unverified claim.
9. Match the export template to the stated target industry using the subject's own template table, and for `zh` resumes confirm the export path used carries CJK support, rendering a page to check the glyphs rather than trusting the file extension.
10. Record the verdict in the form below, naming the mode and the evidence for any FAIL.

## Verdict form

`RESUME-ASSISTANT-VERIFY: PASS` or `RESUME-ASSISTANT-VERIFY: FAIL <mode> <evidence>` with fields: commands checked, facts traced (n checked, n untraceable), score recomputed versus stated, grade consistent (yes or no), keyword coverage recomputed versus reported, export format and template checked, and evidence source.

## Worked example

An example run: a candidate's resume is polished and rescored, rising from 68 to 84, and customized for a backend role with a reported match gain from 62% to 89%. The checker diffs the polish against the original and finds one bullet now claims the candidate "reduced API latency by 40%," a figure present nowhere in the original, and recomputes keyword coverage at 74% rather than 89% because three of the claimed keywords appear only in the report, not in the resume text. Verdict: `RESUME-ASSISTANT-VERIFY: FAIL invented-experience-and-match-overstatement one quantified claim untraceable to the original; keyword coverage recomputed 74% against reported 89%`. Both are corrected before the resume is sent anywhere.

## Limits

This checker verifies fidelity to the candidate's own record; it cannot verify that the original resume itself is truthful, which remains the candidate's responsibility. It cannot judge whether a truthful bullet is well written, only that it is supported and that scores and coverage figures are honestly computed. ATS behavior varies by employer system, so a format this checker accepts may still parse differently in a specific vendor's pipeline. Hiring outcomes are beyond any checker's reach.

A PASS covers the versions examined: the original, the output, and the export named in the verdict. Any later edit to the resume, however small, reopens the fidelity question for the edited statements and needs a fresh diff before the file is sent.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "resume-assistant-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
