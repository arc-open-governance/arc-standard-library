---
name: telegram-verification-checker
description: Use when an agent has run Telegram (telegram by codedao12) and its output is about to be trusted: checks a Telegram Bot API design for the required inputs, strict command routing, safe update handling, 429 backoff, and token hygiene, against the design artifacts the skill produces. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside telegram; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: telegram
  subject-publisher: codedao12
  subject-version: 1.0.1
---

# Telegram Verification Checker

Telegram is a design skill: it produces a production-oriented plan for building a Telegram bot on the Bot API with direct HTTPS requests and no SDKs. Its expected output is a command design, an update flow plan, and an operational checklist, drawing detail from its reference files: `references/telegram-bot-api.md` for endpoints and update types, `references/telegram-commands-playbook.md` for command UX, `references/telegram-update-routing.md` for update normalization and routing, and `references/telegram-request-templates.md` for HTTP payload templates. A design that looks polished can still be unsafe or unbuildable in specific, checkable ways: a token written into an example, a webhook with no secret, a polling loop with no offset discipline, no plan for rate limits. This checker audits the design artifacts against the skill's own required inputs and operational and security notes before anyone builds on them.

## What the subject claims

- The skill is a "production-oriented guide for building Telegram bot workflows via the Bot API," using plain HTTPS and no SDKs, and it declares itself not a fit for full SDK integrations or complex in-process media streaming.
- Required inputs are named: a bot token and base API URL, an update strategy (webhook or long polling), a command list with conversation tone, and allowed update types with a rate-limit posture.
- The expected output is "a clear command design, update flow plan, and operational checklist."
- Operational notes require strict command routing (naming `/start`, `/help`, `/settings`, `/status`), validation of incoming update payloads and chat context, and handling 429 responses with backoff while avoiding message bursts.
- Security notes are two and specific: "Never log tokens," and use webhooks with a secret token header when possible.
- The skill directs detail into its four reference files (bot API, commands playbook, update routing, request templates) and instructs keeping the SKILL.md itself short, so a design that ignores the routing and template references has skipped the skill's own substance.

## Failure modes this checker watches

**Token exposure in the artifacts.**
A real bot token appears in the design document, a request template, an example payload, or a logging recommendation. A token in a written artifact gets committed, shared, and screenshotted, and whoever holds it controls the bot. Placeholder-shaped examples are fine; a live token is a compromise the moment it is written down.

**Webhook without a secret.**
The update flow chooses webhooks but omits the secret token header the skill recommends, leaving the endpoint open to forged updates from anyone who finds the URL. The bot then acts on attacker-authored messages as though Telegram sent them.

**Dual update strategies.**
The plan leaves both a webhook set and long polling running, or never calls the step that clears one when switching, so updates are consumed twice, lost, or met with conflict errors. Bots built this way reply twice to some users and ignore others, and the design stage is where the conflict should have been caught.

**No offset or acknowledgement discipline.**
A polling design that does not advance and persist the update offset reprocesses the same updates after every restart, re-sending messages and re-executing commands. Duplicate side effects in a loop are a design omission, not a runtime surprise.

**Missing 429 and burst posture.**
The design names no backoff behavior for rate limit responses and no pacing for outbound messages, against the skill's explicit operational note. The first busy day gets the bot throttled or banned, and bulk notifications to users become the burst that triggers it.

**Routing and validation gaps.**
Commands outside the strict routing set are handled ad hoc, update payloads are trusted without validation, or allowed update types are never declared, so the bot reacts to edits, channel posts, or inline queries it was never designed for. Undeclared surface is unreviewed behavior.

**Scope creep past the declared fit.**
The design quietly promises what the skill says it is not for: a full SDK framework integration, or complex media uploads and streaming handled in-process. The plan inherits expectations the underlying approach cannot meet, and the mismatch surfaces mid-build as rework or as a bot that chokes on the media workload it promised.

## Procedure

1. Collect the design artifacts: the command design, the update flow plan, the operational checklist, and any request templates or example payloads produced. Refuse to verify a design that exists only as a verbal summary.
2. Check the required inputs are all present and decided: token handling (not the token value), base API URL, one update strategy chosen (webhook or long polling, not both), command list with tone, allowed update types, and a rate-limit posture. Any undecided input is reported as an open gap, not assumed.
3. Search every artifact for a token-shaped string and for the actual token if it was handled during the session. A live token anywhere in the artifacts is a FAIL under token exposure; confirm logging guidance explicitly excludes tokens.
4. If the strategy is webhook, confirm the design specifies the secret token header and its validation on receipt. If polling, confirm the design specifies offset advancement, persistence across restarts, and acknowledgement of processed updates.
5. Confirm the strategy switch is clean: the plan includes deleting a webhook before polling, or setting one before webhook operation, so the two never run together.
6. Check the command design against strict routing: `/start`, `/help`, `/settings`, and `/status` or a documented equivalent set, each with defined behavior, and a defined response for unknown commands.
7. Check the operational checklist for 429 backoff (with growing delays, not fixed retry) and an outbound pacing rule that prevents message bursts.
8. Confirm update payload validation and chat context checks are specified before any command executes, and that allowed update types are enumerated rather than defaulted to everything.
9. Check the design against the skill's declared fit: no SDK dependency presented as required, and any media handling stays within what plain HTTPS request patterns can carry, or is explicitly flagged as out of scope.
10. Confirm the design actually used the reference layer: command behavior consistent with the commands playbook, routing consistent with the update routing reference, and payload shapes matching the request templates rather than invented formats.
11. Record the verdict in the form below, naming the mode and the evidence for any FAIL.

## Verdict form

`TELEGRAM-VERIFY: PASS` or `TELEGRAM-VERIFY: FAIL <mode> <evidence>` with fields: artifacts reviewed, required inputs decided (n of 4), strategy chosen (webhook or polling), secret or offset discipline specified (yes or no), token found in artifacts (yes or no), 429 posture present (yes or no), and evidence source.

## Worked example

An example run: a design is produced for a command-first support bot using long polling, with a clean command table and request templates. The checker finds the required inputs mostly decided, but the update flow plan never mentions persisting the polling offset, and the operational checklist has no 429 entry. On the first restart the bot would replay its backlog and re-send answers, and on the first busy day it would retry against rate limits without backoff. Verdict: `TELEGRAM-VERIFY: FAIL offset-and-backoff-gaps polling plan lacks offset persistence and checklist lacks any 429 backoff posture`. Both are added to the design before build work begins.

## Limits

This checker audits a design, not a running bot: it can confirm the plan specifies the right disciplines but cannot prove the implementation followed the plan, which needs its own review once code exists. It cannot test the bot against Telegram's live API or verify a real token's permissions. It judges the design against the subject skill's stated notes and the Bot API patterns its references describe, not against every framework convention a builder might prefer.

A PASS covers the design as written at check time. Changing the update strategy, the command set, or the hosting shape afterward reopens the questions this checker answered, and the revised design deserves a fresh pass.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "telegram-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
