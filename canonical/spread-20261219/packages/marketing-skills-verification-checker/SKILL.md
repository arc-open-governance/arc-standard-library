---
name: marketing-skills-verification-checker
description: Use when an agent has run Marketing Skills (marketing-skills by jchopard69) and its output is about to be trusted: verifies the deliverable came from the correct module under references/, that no metrics or keyword volumes were invented, and that assumptions are labeled and deliverables are concrete. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside marketing-skills; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: marketing-skills
  subject-publisher: jchopard69
  subject-version: 0.1.2
---

# Marketing Skills Verification Checker

Marketing Skills is one installed skill containing 23 marketing modules vendored under `references/<module>/SKILL.md`, from `page-cro`, `seo-audit`, and `copywriting` to `pricing-strategy`, `paid-ads`, `ab-test-setup`, and `analytics-tracking`. The workflow is a router: identify the module that matches the request, read that module's file, then deliver practical outputs, drafts plus checklists, biggest levers first. Marketing deliverables are persuasive by design, which is exactly why they need a checker: a confident recommendation built on an invented conversion rate or a keyword volume nobody measured will be acted on with real budget. This checker verifies provenance, evidence, and labeling before the deliverable is trusted.

## What the subject claims

- It contains "23 marketing modules" offering "checklists, frameworks, and ready-to-use deliverables" for CRO, SEO, copy, analytics, experiments, pricing, launches, ads, and social.
- The usage rule is explicit: "Identify the module that matches the request", then "Read the corresponding `references/<module>/SKILL.md` file", then "Apply the framework and deliver practical outputs (drafts + checklists)".
- Output rules: "Prefer 80/20: biggest levers first."
- The evidence rule: "Never invent metrics or keyword volumes. If missing, label assumptions."
- The deliverable rule: "When possible: include copy/paste drafts and an implementation checklist."
- The content is vendored in full from `coreyhaines31/marketingskills` under `references/`, with the top-level file acting as "a simple router to load the right module".

## Failure modes this checker watches

**Invented metrics presented as data.** A deliverable that cites a conversion rate, a traffic figure, a keyword search volume, or a benchmark uplift with no source is the central failure this subject's own rules name. Invented numbers in a marketing plan get budgeted against, promised to clients, and compared against real results later, where the gap reads as execution failure rather than fabrication.

**Assumptions wearing the clothes of findings.** The rule is to label assumptions when data is missing. A pricing recommendation or an A/B test plan that quietly assumes a baseline conversion rate, a sample size, or a traffic level produces a confident plan whose load-bearing numbers were never checked. Unlabeled assumptions fail even when the advice is otherwise sound.

**Wrong module, or no module.** With 23 modules, adjacent picks are easy: `page-cro` instead of `signup-flow-cro`, `copy-editing` instead of `copywriting`, `seo-audit` advice for a `programmatic-seo` build. A deliverable produced from general knowledge without reading any module file, or from the wrong module, loses the specific framework the user installed the skill for, and its checklist items drift generic.

**Deliverable drift.** The promised shape is drafts plus an implementation checklist, biggest levers first. Output that is all strategy prose with nothing copy-paste ready, or a long undifferentiated list where a minor tweak ranks beside the main lever, fails the subject's own output rules even if every sentence is true.

**Claims about the user's market stated as fact.** Competitor claims from `competitor-alternatives`, persuasion claims from `marketing-psychology`, or audience claims inside ad and social drafts are assertions about real businesses and real people. Stated without a source or a label, they can end up published on a live page, where an unverified competitor claim is a legal and reputational exposure, not a style issue.

**Analytics and schema output that would not run.** `analytics-tracking` deliverables name GA4 and GTM events, and `schema-markup` deliverables are structured data meant to be pasted into a page. Event names that do not match the plan's own naming convention, or JSON-LD with invalid types or placeholder values left in, fail silently in production: nothing errors, the data just never arrives or the rich snippet never shows.

**Stale or mismatched framework application.** The vendored modules encode particular playbooks; a deliverable can follow a module faithfully and still mismatch the user's actual situation, for example a `launch-strategy` plan for a product with no audience, or `programmatic-seo` templates proposed where no data source exists to fill them. The checker flags deliverables whose module preconditions are absent from the brief, because a checklist completed against missing inputs produces confident empty work.

**Effort and timeline claims without basis.** Plans routinely promise outcomes by a date or with an effort estimate. Like metrics, timelines in a deliverable get planned against, and an invented "two weeks to results" for an SEO change or an A/B test that needs months of traffic at the site's real volume is a fabrication in calendar form. Test duration claims in particular must be consistent with the traffic assumptions stated or labeled in the same document.

## Procedure

1. Establish provenance: identify which module the request maps to from the router list, confirm that module's `references/<module>/SKILL.md` was actually read, and name it in the verdict. A deliverable with no identifiable module fails.
2. Extract every number in the deliverable: metrics, percentages, volumes, prices, timelines, sample sizes. For each, require either a source the user supplied, a cited external source, or an explicit assumption label in the text. Any unsourced, unlabeled number fails the run.
3. Check the assumption labels are honest: a figure labeled as an assumption must not reappear later in the document treated as a measured fact (for example, an assumed baseline used to compute a projected uplift stated as a forecast).
4. Compare the deliverable against the module's own framework: the module's named steps, checklist items, or required components should be visibly covered. Missing framework elements that the module treats as mandatory fail; note them by the module's own names.
5. Check the output shape: at least one copy-paste ready draft where the module calls for one, an implementation checklist, and ordering that puts the biggest levers first rather than burying them.
6. For competitor, market, or audience claims, require a source or a hedge in the text itself, since this copy is liable to be published as written.
7. For technical deliverables, validate the artifacts: JSON-LD from `schema-markup` must parse as JSON and use real values rather than placeholders; event plans from `analytics-tracking` must use one consistent naming scheme; an `ab-test-setup` plan must state its baseline and traffic assumptions or label them missing.
8. Confirm nothing in the deliverable contradicts the subject's output rules: no invented metrics or keyword volumes, assumptions labeled, 80/20 ordering respected.
9. Check the module's preconditions against the brief: if the module assumes an existing audience, a data feed, a baseline measurement, or a live funnel, and the user's situation as stated lacks it, require the deliverable to name the gap rather than proceed as if the input existed.
10. Audit timeline and effort claims the same way as metrics: each needs a basis in the document (traffic assumptions for test duration, team size for effort) or an assumption label. A test plan whose stated duration cannot reach significance at its own assumed traffic fails on internal inconsistency.
11. Where the deliverable includes copy intended for publication (ad copy, landing page drafts, social posts), check factual claims inside the copy itself, not just the strategy sections: prices, product capabilities, and guarantees stated in a draft headline are claims the business will be held to.

## Verdict form

`MARKETING-SKILLS-VERIFY: PASS` or `MARKETING-SKILLS-VERIFY: FAIL <mode> <evidence>` with fields: module used (name), numbers checked (count, sourced or labeled n of m), framework elements covered, deliverable shape (draft present, checklist present, 80/20 order), technical artifacts validated (where applicable).

## Worked example

An example run: an agent uses the `seo-audit` module and delivers an audit stating a target keyword "gets about 40,000 searches a month" and projecting a traffic uplift from fixing title tags. The checker finds no keyword tool output or user-supplied data behind the volume, and the figure is not labeled an assumption, which the subject's own rules forbid. Verdict: `MARKETING-SKILLS-VERIFY: FAIL invented-metric keyword volume 40,000 stated without source or assumption label`. The deliverable is reissued with the volume removed and the projection reframed as conditional.

## Limits

This checker verifies evidence discipline and fidelity to the module, not marketing quality: a fully sourced, well labeled deliverable can still be poor strategy. It cannot verify external figures against tools it has no access to; where a number claims a source, it checks that the source is named and the number matches it, not that the source itself is authoritative. It does not judge brand voice or taste in copy drafts.

Finally, this checker reads the module files as the standard and the
deliverable as the claim. It does not rewrite the deliverable itself;
where it fails a run, it names the rule, the module, and the offending
line so the author can repair the deliverable at its source. A checker
that quietly fixes copy would hide exactly the habits it exists to catch.

The verdict names the module and the deliverable version it checked,
because marketing drafts iterate quickly. A PASS on Tuesday's draft
says nothing about Thursday's edit, and new numbers introduced in a
later draft need a fresh pass, not the borrowed authority of this one.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "marketing-skills-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
