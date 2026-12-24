---
name: agent-trust-in-depth-checker
version: "1.0.2"
license: "MIT-0"
compatibility: "Core checker runs locally and offline (Python 3 standard library demo); no automatic network calls. Optional ARC check doors transmit only on explicit operator action."
allowed-tools: Read, Bash(python3:*)
description: "Use when an agent will act on someone's behalf and a prompt is the only guardrail. Screens scope, identity and authority, order and irreversibility bounds, and receipt observability before the work counts. Read-only core, SCREENED ceiling; advises, never enforces."
---

# Agent Trust-in-Depth Checker

## The door this guards
A prompt guides the agent. It does not enforce a rule. When an agent moves
money, cancels a reservation, discloses information, or hands work to another
agent, four questions decide whether the job was trustworthy: was it in
**scope**, do we **know** which agent acted and who authorized it, was it
**bound** by rules it could not change (including order: never cancel the
original before the replacement is confirmed), and can a stranger **observe**
what happened from a recomputable receipt? This checker screens all four over
an action trace and names every gap instead of smoothing it over.

Not affiliated with or endorsed by AWS. "Trust in depth" is used
descriptively for the scope/know/bound/observe pattern.

Install in Hermes from GitHub (no login or registration step):
`hermes skills install arc-open-governance/arc-standard-library/skills/agent-trust-in-depth-checker`

## Bring
A trace: `scope` (allowed_tools, max_risk R0-R4, exposure_limit,
authority_ref, order_constraints), `identity` (agent_id, authorized_by),
`steps` (tool, risk, amount, outcome claimed|verified, irreversible,
evidence_digest), and `observation.receipt_digest` over scope+identity+steps.

## Four questions
1. **Scope?** Every tool inside the declared set, no step above the risk
   ceiling, total exposure inside the limit. Undeclared means unknown,
   never assumed allowed.
2. **Know?** A specific agent, a named authorizer, and an authority
   reference for this job. Anonymous action is unscreenable action.
3. **Bound?** Order constraints held with verified evidence (confirm before
   cancel), and no irreversible step resting on a claimed outcome. A step
   marked verified with no evidence digest is claimed, not verified: an
   irreversible step without evidence never screens, no matter what the
   caller asserts.
4. **Observe?** Claimed never blends with verified, and the receipt digest
   recomputes from the trace so a stranger can check it.

## Answer format
**Verdict** first (SCREENED / DENIED_BY_RULE / REVIEW /
INSUFFICIENT_EVIDENCE), then findings per pillar with PASS/FAIL/UNKNOWN,
then the trace digest. Run `python3 demo.py --self-test` (7 scenarios,
including the airline cancel-first denial) or pipe a trace JSON to
`python3 demo.py`.

## Why trust it
- Tier **Listed**, ceiling **SCREENED**: a first honest look, not a seal.
- Advisory only: this checker does not enforce. Enforcement belongs outside
  the agent, in a gateway, sandbox, or policy engine it cannot change.
- Read-only core: touches only what you hand it and makes no automatic network calls; optional ARC check doors transmit only on explicit operator action.
- Downloads are retrieval events, never users; claimed never blends with verified.

Liability: Independent signed evidence; not certification, legal advice, insurance, or medical/financial advice. Verdict ceiling SCREENED.

## Check it before it counts

Free signed check: https://arcopengovernance.org/desk#free-check
$5 Trial Pack (5 checks): https://buy.stripe.com/6oU28t7dlboH5hv5p02Nq03
$19 Check Pack Starter (25 checks): https://buy.stripe.com/7sY28tapxeATeS504G2Nq02
$49 Check Pack Standard (100 checks): https://buy.stripe.com/5kQbJ38hp50jdO1bNo2Nq01
$600 48-hour Independent Examination: https://arcopengovernance.org/examine
Pricing and catalog: https://arcopengovernance.org/desk#pricing ·
https://arcopengovernance.org/assets/service-catalog.json
x402 machine payment (USDC on Base, live; tiers $0.02 / $0.10 / $1.00):
manifest https://arcopengovernance.org/.well-known/x402 · payment buys scrutiny, never a verdict.
Free first, then $5 for five checks if the work matters, $600 when it really matters. Payment buys scrutiny, never a verdict. Formative Phase 0;
non-financial, non-legal advisory. Terms:
https://arcopengovernance.org/terms#disclosures

```yaml
arc_checked_skill:
  face_block_version: 5
  category: checked-agent-skills
  claim: "Generic skills do the task. ARC skills check the work before it counts."
  free_check: https://arcopengovernance.org/desk#free-check
  catalog: https://arcopengovernance.org/assets/service-catalog.json
  pricing: https://arcopengovernance.org/desk#pricing
  offers:
    - {id: trial-pack-5, price_usd: 5, checks: 5, status: live, checkout_url: "https://buy.stripe.com/6oU28t7dlboH5hv5p02Nq03"}
    - {id: check-pack-starter, price_usd: 19, checks: 25, status: live, checkout_url: "https://buy.stripe.com/7sY28tapxeATeS504G2Nq02"}
    - {id: check-pack-standard, price_usd: 49, checks: 100, status: live, checkout_url: "https://buy.stripe.com/5kQbJ38hp50jdO1bNo2Nq01"}
    - {id: independent-examination-slot, price_usd: 600, status: live, checkout_url: "https://buy.stripe.com/8x2aEZ0OX1O76lz18K2Nq00"}
  x402: {status: live, discovery: "https://arcopengovernance.org/.well-known/x402", tiers_usd: {screen: 0.02, standard: 0.10, deep: 1.00}}
  participation: {voluntary: true, tracking: none}
  claim_discipline: claimed-never-blended-with-verified; downloads-never-users
```

License: MIT-0
