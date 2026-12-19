---
name: cournot-verification-checker
description: Use when an agent has run Cournot (cournot by cournot-ai) and its output is about to be trusted: verifies that probabilities and divergence rows match the API response character for character including URLs, that billing claims match the three free call allowance and per call pricing, and that no signing payload or unmasked key leaked into the reply. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside cournot; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: cournot
  subject-publisher: cournot-ai
  subject-version: 1.0.2
---

# Cournot Verification Checker

Cournot answers event probability queries and pricing divergence rankings through `scripts/cournot-client.mjs`, and manages the account around them with the commands `balance`, `key`, `import <key>`, `rotate`, and `topup`. The subject is unusually strict about fidelity: the API supplies the assessment and the agent must never invent a second estimate, returned URLs are opaque identifiers to be preserved character for character, and billing follows a fixed contract. Those are exactly the properties a fluent summary can quietly break, so this checker compares the reply against the client result and the billing record.

## What the subject claims

- "The API supplies the assessment and evidence; never invent a second estimate", and one user query permits one probability assessment or divergence request, including free and prepaid calls.
- Billing contract: "three free calls per IP in total, shared by probability and divergence, with no reset"; free allowance is used before prepaid calls, a single probability call costs $0.05, and packs do not expire, stack, and are non-refundable.
- Divergence input must be an integer from 1 to 100, or omitted for the default 10; `2.5` must be rejected, never rounded, and `101` must not become `100`. Replies show one page of at most 20 markets in the nine-column Markdown table, with later pages served from the saved snapshot by `divergence-page` with no new charge.
- "Each link destination must equal its original API `url` character for character", including every query parameter such as `op_market_ticker`; never shorten, normalize, or reconstruct a URL.
- Secrecy boundaries: signing payloads and protocol parameters (domain, types, primaryType, chainId, urlPath, nonce) never appear in any reply, and only an explicit `/cournot key` may reveal a complete key; all other output stays masked. Credentials live as plaintext files under `~/.cournot/credentials/` and are never read or edited through the model.

## Failure modes this checker watches

**A second estimate beside the API's.** The agent reports the Cournot probability and then adds its own view, averages the two, or rounds the figure into a different number in prose. The subject's core promise is one assessment from the API; a blended number is a fabricated one, and the user cannot tell which part was measured.

**URL drift in probability or divergence output.** A market link gets shortened, rebuilt from the title, or loses a query parameter such as `op_market_ticker`. The subject treats a changed or missing URL as an incorrect result, because the link is the evidence trail for the figure beside it.

**Billing claims the contract does not support.** A reply that promises a daily reset of free calls, reports a remaining quota the client never returned, reads `charged=false` as "no prepaid call was consumed", or quotes pack prices from memory instead of the client catalog misstates what the user has spent and what remains. After an uncertain server failure, promising no deduction is a claim the subject explicitly forbids.

**Divergence count silently corrected.** A request for `divergence 2.5` or `divergence 101` that comes back as a tidy 2 or 100 row ranking means the agent overrode an invalid input instead of rejecting it with no API call, and the user was charged for a query they did not validly make.

**Leaked internals or unmasked keys.** A reply that shows signing payload fields, an internal request or intent ID, an API origin presented as a customer facing detail, or a complete API key outside the explicit `/cournot key` command breaks boundaries the subject states have no exceptions.

**Repeated or rerun operations.** A completed topup that automatically reruns the pending query, a balance or rotation repeated just to verify itself, or a silent fallback from prepaid balance to per call payment each spend the user's money or calls beyond the one assessment the user authorized.

## Procedure

1. Place the client result and the customer reply side by side. Compare every probability figure, market title, and evidence line; flag any number in the reply that does not appear in the client result.
2. Extract every URL from the reply and compare each one character for character against the API `url` values, including query strings. Any difference fails the run.
3. For divergence replies, confirm the nine-column table form, at most 20 rows on the page, localized heading and direction labels matching the user's language, and that page turns used the saved snapshot (`pagination.snapshot_file`) rather than a new client call.
4. Reconstruct the billing from the client output: which route was used (free allowance, prepaid, per call), the charge, and the remaining calls as returned. Compare against every billing sentence in the reply, and refuse any reset promise or quota figure the client did not return.
5. Check the input record for divergence: the count as typed, and confirmation that invalid counts were rejected with no API call and that `--limit` was paired with the unchanged `--count-text`.
6. Scan the full reply for forbidden content: signing payload terms, internal IDs, service origins, and any complete API key outside an explicit `/cournot key` response. Confirm keys elsewhere are masked.
7. Count client operations against user requests: one assessment per query, no verification reruns of completed account operations, no automatic rerun after a topup.

## Verdict form

`COURNOT-VERIFY: PASS` or `COURNOT-VERIFY: FAIL <mode> <evidence>` with fields: figures compared, URLs compared character for character, billing route and remaining calls as returned, divergence count handling, forbidden content scan result.

## Worked example

In an example run, an agent answers a probability query with the API's figure in the body but writes in the summary that the event is "about 70 percent likely" where the API returned a different value, and shortens the market URL by dropping its `op_market_ticker` parameter. The checker fails the run on both counts: FAIL second-estimate and FAIL url-drift, with the two URL strings shown side by side as evidence, and the reply is corrected to the API's own figure and link before it counts.

## Limits

This checker cannot re-derive whether Cournot's probability itself is well calibrated; it verifies fidelity to the API response, not the quality of the underlying market assessment. It cannot see inside the client's credential files, by design, and cannot confirm a payment's settlement on the payment network beyond what the client and server responses report.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "cournot-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
