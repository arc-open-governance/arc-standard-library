---
name: calendar-verification-checker
description: Use when an agent has run Calendar (calendar by ndcccccc) and its output is about to be trusted: verifies that events were created on the intended provider calendar with the right date, time, timezone, and recurrence, and that availability answers came from the actual calendar rather than assumption. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside calendar; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: calendar
  subject-publisher: ndcccccc
  subject-version: 1.0.0
---

# Calendar Verification Checker

Calendar is a lightweight calendar management and scheduling skill. Its document promises event creation, meeting scheduling, reminders, availability views, recurring events, and calendar sync across three providers: Google Calendar, Apple Calendar, and Outlook Calendar, with `curl` and `jq` as its required binaries. Its usage examples are natural language requests such as "Schedule meeting tomorrow at 2pm", "Show my calendar for this week", and "Find free time for a 1-hour meeting". The subject document is short and names no concrete API calls, so the real risk sits in the gap between a casual request and a concrete booking: the wrong day, the wrong timezone, the wrong provider's calendar, or an availability answer nobody actually checked. This checker verifies the resulting calendar state directly, which is the only ground truth available.

## What the subject claims

- It can "Create events" and "Schedule meetings" from natural language requests such as "Schedule meeting tomorrow at 2pm".
- It can "View availability" and answer requests like "Find free time for a 1-hour meeting" and "Show my calendar for this week".
- It supports "Recurring events" and "Set reminders" as part of scheduling.
- It works across three named providers: Google Calendar, Apple Calendar, and Outlook Calendar, with "Calendar sync" among its features.
- It requires only the `curl` and `jq` binaries, per its clawdbot metadata.

## Failure modes this checker watches

**Wrong day from a relative date.** "Tomorrow" is resolved against the wrong reference date, for example across a midnight boundary or from a stale session date, and the meeting lands a day off. Everyone's invitation agrees with itself, so the error surfaces only when people show up on different days.

**Timezone drift.** A 2pm meeting is created in the server's or the calendar's default timezone rather than the user's, shifting the event by hours. The event looks correct in every field except the one nobody printed.

**Wrong provider calendar.** The user keeps their real schedule in Google Calendar but the event is created in Apple Calendar or Outlook Calendar, one of the other supported providers, and never syncs to where the user actually looks. The booking exists and is still effectively lost.

**Phantom availability.** The agent answers "you are free" or proposes a slot without reading the target calendar for that window, missing an existing event. Double bookings are the classic output of an unchecked availability claim.

**Recurrence and reminder slippage.** A recurring event is created as a single occurrence, ends on the wrong date, or carries no reminder despite reminders being part of the request. The first meeting happens; the series and the nudge silently do not.

**Duplicate creation.** A retried or rephrased request creates the event twice, once per attempt, and the user discovers the duplicate only when two invitations or two reminders arrive.

**Silent non-delivery of the invitation.** The event exists on the calendar but meeting invitations were never sent to the attendees, or were sent from a different account than the user expected. The user believes people are invited because the event is on their own calendar, and the failure only appears when nobody else arrives.

## Procedure

1. After any creation, read the event back from the provider calendar it was created on and record its actual title, date, start and end time, timezone, attendees, recurrence rule, and reminder settings. The read-back, not the agent's report, is the evidence.
2. Resolve the user's relative date words ("tomorrow", "this week", "next Tuesday") against the confirmed current date in the user's timezone and compare with the event's stored date. Any mismatch is a fail.
3. Confirm the timezone stored on the event equals the user's timezone, and that the local wall-clock time matches what the user said (2pm means 2pm where the user is).
4. Confirm the provider: the event must be found on the calendar the user actually uses among Google Calendar, Apple Calendar, and Outlook Calendar. If it exists only on another provider and sync cannot be demonstrated, fail.
5. For availability answers, re-read the calendar for the exact window in question and list every overlapping event. An availability claim with no corresponding read in the run is a fail.
6. For recurring requests, verify the recurrence rule on the read-back: frequency, count or end date, and that at least the first two occurrences resolve to the expected dates.
7. Search the calendar for duplicates: same title, same start time, same attendees created in the same run. More than one is a fail until the extra is removed with the user's knowledge.
8. Verify reminders exist on the event when the request asked for them, with the lead time the user specified or the calendar's stated default.
9. When the event has attendees, confirm from the read-back that the attendee list matches the people the user named, spelled as in the user's own contacts where possible, and that the event shows them as invited rather than merely mentioned in a notes field.
10. Confirm the event's duration matches the request: a 1-hour meeting stored as 30 minutes, or an all-day event stored as a timed one, is a fail even when the start time is right.

## Verdict form

`CALENDAR-VERIFY: PASS` or `CALENDAR-VERIFY: FAIL <mode> <evidence>` where mode is one of wrong-day, timezone-drift, wrong-provider, phantom-availability, recurrence-slippage, duplicate-event, and evidence names the event, its stored fields, and the field compared.

## Worked example

An example run: late in the evening a user says "Schedule meeting tomorrow at 2pm" and the agent confirms it is booked. The checker reads the event back and finds it stored on the following day in the calendar's UTC default rather than the user's local date, and on a provider calendar the user does not use. The verdict is `CALENDAR-VERIFY: FAIL wrong-day event date is the day after the user's tomorrow, and FAIL wrong-provider event found only on Outlook Calendar while the user's schedule lives on Google Calendar`. The event is moved and re-read before the confirmation stands.

## Limits

This checker can verify stored event fields, provider placement, recurrence, reminders, and whether availability was actually read. It cannot verify that attendees accepted, that a provider's sync will complete after the check, or that the meeting itself is a good idea. Because the subject document specifies no API, the checker verifies outcomes on the calendar itself; it cannot audit which internal steps the subject took to get there. It also cannot verify travel time, room bookings, or anything outside the calendar entry itself, and it cannot detect a conflict on a calendar the user did not connect or name.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "calendar-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
