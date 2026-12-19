---
name: ai-web-automation-verification-checker
description: Use when an agent has run AI Web Automation (ai-web-automation by arthasking123) and its output is about to be trusted: checks that a form submission, scrape, scheduled monitor, or automated test actually did what the run claimed, field by field and run by run, rather than reporting success from the command alone. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside ai-web-automation; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: ai-web-automation
  subject-publisher: arthasking123
  subject-version: 1.0.0
---

# AI Web Automation Verification Checker

AI Web Automation runs web tasks through the `openclaw run web-automation` command: form filling against a `--url` with a `--data` JSON payload, page scraping with `--action "scrape"`, scheduled monitoring with `--action "cron"` and a `--schedule` expression, and automated testing with `--action "test"`. It advertises Selenium and Puppeteer under the hood, multi-browser support, an automatic retry mechanism, a proxy pool, scheduled task dispatch, and email or notification integration. Every one of those features can report success while the underlying page did something else: a form can accept a submission and silently drop a field, a scrape can return a login wall, and a retry can submit the same form twice. This checker verifies the run against the page and the schedule, not against the command's own exit report.

## What the subject claims

- Form filling runs as `openclaw run web-automation --url "https://example.com/form" --data '{"name": "test"}'`, taking the target URL and a JSON data payload.
- Scraping runs with `--action "scrape"`, scheduling with `--action "cron" --schedule "0 */6 * * *" --target "monitor"`, and testing with `--action "test"`, all through the same command.
- The feature list claims Selenium and Puppeteer support, multi-browser support, an automatic retry mechanism, proxy pool support, scheduled task dispatch, and email or notification integration.
- Pricing is stated as per-task ($5-20), monthly subscription ($50-150), and enterprise on request, so a run reported as billable work should correspond to a task that actually completed.
- The stated capability list is form filling, data scraping, scheduled tasks, automated testing, API testing, website monitoring, and automated submission, so each run should be classifiable under one named capability with a matching action flag.

## Failure modes this checker watches

**Submitted-but-different.**
The form accepted a submission, but one or more fields from the `--data` payload were dropped, truncated, reformatted, or placed in the wrong input, because the page's field names or types did not match the payload keys. The run reports success while the receiving system holds different data than the user sent, and the error surfaces only downstream.

**Retry double-submit.**
The automatic retry mechanism fires after a slow or ambiguous first attempt and submits a non-idempotent form a second time. Orders, registrations, or applications get duplicated, and the run log reads as one successful task rather than two submissions.

**Scrape of the wrong page.**
The proxy pool or a redirect lands the scrape on a login wall, a consent screen, a CAPTCHA page, or a regional variant, and that page's text is returned as the target's content. The output looks structured and complete, so the substitution stays silent unless someone compares it against the live URL.

**Cron drift.**
The `--schedule` expression is registered in a different timezone or with a shifted field than intended, so the monitor runs at the wrong hour, runs far more often than intended, or never runs. A monitoring task that silently never fires is worse than one that errors, because the absence of alerts gets read as the absence of problems.

**Test without assertions.**
The `--action "test"` run loads the page and reports a pass based on reachability alone, without checking the elements or content the test was meant to confirm. A broken page that still returns HTTP 200 passes, and the green result becomes false assurance.

**Stale scrape presented as current.**
A scheduled scrape returns cached or previous-run content after the live page changed or failed to load. Figures quoted from the scrape carry no timestamp the reader can check, so old data circulates as a fresh read.

**Notification fired on exit, not on outcome.**
The email or notification integration sends its success message when the command finishes, not when the target confirms the work. Stakeholders act on the notification, so a premature success message propagates the run's own unverified claim to everyone downstream before any checker can intervene.

## Procedure

1. Recover the exact command that ran: the `--url`, the full `--data` payload if any, the `--action`, and the `--schedule` and `--target` for cron runs. Refuse to verify a run whose command cannot be reconstructed.
2. For a form run, obtain the receiving side's record (confirmation page, confirmation email, or the target system's stored entry) and compare every payload field against it, key by key. Any field missing or altered is a FAIL, however the run described itself.
3. Count submissions. Check the target's records and the run log for duplicate entries matching the same payload within the retry window. More than one stored submission for one intended task is a FAIL under retry double-submit.
4. For a scrape run, open the target URL independently and compare the returned content against the live page: title, main content block, and at least one value the scrape reported. A login wall, consent page, or stale copy in place of live content is a FAIL.
5. For a cron run, expand the `--schedule` expression into its next five fire times in the stated timezone and compare them against the intended cadence. Then confirm from the run history that the last scheduled fire actually executed.
6. For a test run, ask what was asserted. If the output names no checked element, text, or condition beyond the page loading, mark the result unverified rather than passed.
7. Check timestamps. Every scraped figure or monitoring result must carry the time of the run that produced it; a result with no run time, or a run time older than the schedule implies, is stale until re-run.
8. Where a notification was sent, compare its wording and send time against the verified outcome. A success notification that predates confirmation, or that survives a FAIL verdict uncorrected, is itself reported in the verdict.
9. For API test runs, confirm the run recorded the response status and body it asserted against, not only the request it sent; a test with no recorded response cannot be verified after the fact.
10. Record the verdict in the form below, naming the mode and the evidence for any FAIL.

## Verdict form

`AI-WEB-AUTOMATION-VERIFY: PASS` or `AI-WEB-AUTOMATION-VERIFY: FAIL <mode> <evidence>` with fields: command run, target URL, fields checked (for form runs), submission count, next cron fire times (for cron runs), assertions named (for test runs), and evidence source.

## Worked example

An example run: an agent uses the form mode to submit a registration at a form URL with a five-field `--data` payload and reports the task complete. The checker pulls the confirmation record from the receiving system and finds four fields stored correctly, but the phone number field is empty: the page named that input differently from the payload key, and the form accepted the submission anyway. The checker also finds a single stored submission, so no retry duplication occurred. Verdict: `AI-WEB-AUTOMATION-VERIFY: FAIL submitted-but-different confirmation record shows phone field empty against payload key "phone"`. The registration is corrected before anyone relies on it.

## Limits

This checker cannot see inside the subject's browser session; it verifies outcomes at the receiving system and the live page, not the keystrokes that produced them. It cannot verify tasks whose targets keep no confirmation record or history. It cannot judge whether a scheduled monitor's alert thresholds were well chosen, only whether the schedule fires and the runs happen. Pricing and plan questions are the publisher's stated terms, not something this checker can audit.

A PASS from this checker covers the run that was examined, with the command and evidence named in the verdict. A later run of the same command against a changed page is a new run and needs its own check.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "ai-web-automation-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
