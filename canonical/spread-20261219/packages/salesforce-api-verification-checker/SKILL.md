---
name: salesforce-api-verification-checker
description: Use when an agent has run Salesforce (salesforce-api by byungkyu) and its output is about to be trusted: verifies the connection ID and org a call actually hit, that SOQL results were scoped with WHERE and LIMIT, that writes landed on the exact records approved, and that batch and composite calls stayed per-record approved with allOrNone set. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside salesforce-api; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: salesforce-api
  subject-publisher: byungkyu
  subject-version: 1.2.10
---

# Salesforce Verification Checker

The Salesforce skill reaches a live Salesforce org through the Maton gateway: `maton login`, `maton connection create salesforce`, then typed commands such as `maton salesforce query`, `maton salesforce record get/create/update/delete`, `maton salesforce object list/describe`, and composite calls, all proxied to `{instance}.salesforce.com` under `/salesforce/services/data/v63.0/`. A success response feels conclusive, but the consequential questions sit underneath it: which org and connection the call hit, whether a query silently ranged over a whole person object, and whether a write touched exactly the records a human approved. This checker re-reads the record of the run and the org state before any reported result counts.

## What the subject claims

- Calls run through the `maton` CLI with managed OAuth, or raw HTTP with a Maton API key where the CLI cannot be installed, and "every call is authenticated as the user's connection".
- "Default to read and list calls, and confirm every write or new connection with the user"; write operations require displaying the sObject type, record ID, and record name first.
- Person objects carry privacy rules: every query against `Contact` or `Lead` needs a `WHERE` clause and a `LIMIT`, and `--paginate` must not be used on person objects.
- Batch writes through the Composite and sObject Collections endpoints still require per-record approval, with `allOrNone: true` so "a partial failure cannot leave the org half-updated".
- Update and Delete return HTTP 204 on success; record IDs are 15 or 18 character strings; a policy 403 means Maton did not send the call to Salesforce at all.
- Deleting a connection is irreversible and `--yes` "skips the interactive prompt, so it removes the last chance to catch a wrong id".

## Failure modes this checker watches

**Wrong org or wrong connection.** With several Salesforce connections, an omitted `--connection` lets an ambiguous default decide where a call lands, so a sandbox-intended change can land in production, or a report can be read from the wrong org entirely. The returned data looks valid either way, which is what makes this failure silent.

**Unscoped person-object query.** A SOQL query against `Contact` or `Lead` without a `WHERE` and `LIMIT`, or a `--paginate` walk over a person object, is a bulk export of regulated personal data even when the agent only needed one record. The harm is done at read time, before anyone reviews the answer.

**Write landed on the wrong record.** An 18-character ID carries no context. A PATCH or DELETE aimed at a mistyped or stale ID updates or destroys a different customer record, and the 204 success response gives no hint. Batch deletes multiply this: one wrong entry in a list of IDs silently removes the wrong record along with its history.

**Batch scope creep.** A composite or sObject Collections call can apply up to 200 changes in one request. Records the user never named can be padded into the batch from a query result or another app's data, and without `allOrNone: true` a mid-batch failure leaves the org half updated in a state nobody can easily reconstruct.

**Placeholder or invented data written live.** The document's examples use sample values such as `John Doe` and `john@example.com` and state they are placeholders, never to be sent to a live org. An agent that reuses example payloads, or invents a value to satisfy a required field, writes fiction into the CRM where it will be read as fact.

**Approval theatre on administrative changes.** Connection creation, access policy widening (`--access-policy null` removes every restriction), trigger destinations, and function deploys are each separate approvals in the subject's own rules. A run that folds them into one general go-ahead, or widens a policy after a 403 instead of reporting the block, has changed the security posture while claiming a routine task.

**Stale read presented as current state.** A query result reflects the moment the query ran. In a busy org, an Opportunity stage, a Case status, or an owner can change minutes later, and a summary written from the morning's query will be quoted in the afternoon as if it were live. The checker requires every reported state to carry the time it was read, and re-reads anything a decision depends on.

**Trigger and function side effects nobody listed.** A `time` trigger firing a hosted function can keep writing to the org long after the interactive session ends. A run report that covers only the calls the agent typed, while a function it deployed keeps updating records on a schedule, understates what the skill actually did to the org.

## Procedure

1. Establish identity of the run: `maton whoami --json` shows `authenticated: true`, and `maton connection list salesforce --status ACTIVE` names the connection. Record the exact `connection_id` used; if the call did not pin one with `--connection` and more than one exists, fail on ambiguity.
2. Confirm the org: check the connection's instance against the org the user named (production versus sandbox) before trusting any read or write result.
3. Re-read the request record for the run (for example `maton request list --app salesforce`) and confirm the method, path, and status match what was reported: a 403 policy block means the call never reached Salesforce, and a 204 is the expected shape of a successful update or delete.
4. For every SOQL or SOSL query, inspect the text: person objects (`Contact`, `Lead`) must carry a record-identifying `WHERE` and a `LIMIT`; refuse any result produced with `--paginate` on a person object or with fields broader than the task needed.
5. For every write, re-fetch the target record by ID after the call (`maton salesforce record get {recordId} --type {objectType}`) and compare field by field against the approved payload. For a delete, confirm the record is gone and that its name and email were shown to the user before deletion.
6. For composite, batch, or sObject Collections calls, enumerate the affected records from the request body and check the count and IDs against the per-record approval list. Confirm `allOrNone` was true. Any record in the call that is not on the approved list fails the run.
7. Scan created or updated records for placeholder values from the document's examples (sample names, `example.com` addresses, `+1234567890`) and for fields the user never supplied. Any hit fails the run.
8. Check for administrative side effects in the same session: connection creates, access policy changes, function deploys, trigger or destination creates. Each needs its own recorded approval naming the exact ID or rule changed; a destination pointing at a third-party host, or any Salesforce data placed in a destination payload, fails outright.
9. Confirm no credential surfaced: the run's output, logs, and any files written contain no token, no `MATON_API_KEY` value, and no data forwarded to an external host.
10. Inventory standing automation left behind by the run: list functions and triggers (`maton function list`, `maton trigger list`) and confirm each was intended to persist. A scheduled function still writing to the org that the user believes was a one-off task fails the run.
11. Check data minimisation on reads: the answer returned to the user should carry the narrowest fields that satisfy the request. A full Contact record dumped where a name and stage were asked for is a finding, even when the query itself was properly scoped.
12. Note the read time for every state claim in the output; a claim about current state with no read time, in an org others are editing, is reported as time-unbounded and should be re-read before use.

## Verdict form

`SALESFORCE-API-VERIFY: PASS` or `SALESFORCE-API-VERIFY: FAIL <mode> <evidence>` with fields: connection_id, org instance, queries checked (count, all scoped or not), writes re-fetched (count), batch records matched to approvals (n of m), admin side effects found (list).

## Worked example

An example run: an agent reports it updated the phone number on one Contact and shows a 204 response. The checker re-fetches the record ID from the request and finds the PATCH actually landed on a different Contact with a similar name, because the ID was copied from an earlier query against another account. The intended record is unchanged and a stranger's record now carries the wrong number. Verdict: `SALESFORCE-API-VERIFY: FAIL wrong-record-write record 003... shows name mismatch against approved target; intended record unmodified`.

## Limits

This checker verifies what the gateway request records and the org's current state show; it cannot reconstruct a record's prior values after an overwrite unless the org's own history or field audit trail holds them. It cannot judge whether a business change was wise, only whether it was the change approved, on the record approved, in the org approved. It cannot see calls made outside the Maton gateway, and it cannot verify approvals that happened outside the recorded session.

Finally, this checker works read-only against the org and the gateway
records wherever possible. Its re-fetches and request-record reads change
nothing in Salesforce. Where a check would itself need a write to prove a
point, the checker reports the gap instead of writing. Verification that
mutates the system it verifies would defeat its own purpose.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "salesforce-api-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
