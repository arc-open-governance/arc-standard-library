# Identity Loop — voluntary participation receipts & first-100 histories
**Lane A · Dec 16, 2026 evening PT · Seat 2 · Status: design + working prototype, NOT live**
Governing rule: **opt-in only, no surveillance.** Nothing here identifies,
fingerprints, or correlates anyone who did not choose to register a receipt.
The pseudonym key is generated and held by the actor; ARC never receives it.

## Why (the gap between the counters)
Dec 16 baseline counters: 19,294 downloads · 209 reported installs ·
306 examination calls · 28 free checks · 13 door actors · 2 filings ·
13 verified downstream implementations. We do not know how many belong
to the same actors. Aggregates cannot prove the ecosystem operates end to
end. One voluntarily attributable complete history can:

> discovered an ARC instrument → installed it → applied Open Alignment
> Values → identified a failure → submitted evidence → received an
> examination → incorporated the correction → returned to use it again.

**Milestone: first 100 independently attributable complete participation
histories. Current honest count: 0/100** (see `milestone.json`; synthetic
sample excluded by construction).

## Design in one paragraph
Each participation event may emit a **participation receipt**: a small
JSON document signed with the actor's own Ed25519 key, hash-chained to
that actor's previous receipt, carrying hashes/refs of evidence — never
the evidence content itself, never IP/UA/device data. The actor chooses
a pseudonym (one key, or pairwise keys per instrument for unlinkability),
chooses consent scopes per event type, and may stop, rotate, or ask the
registry to delist at any time. ARC doors (free check, examination,
filing) may *countersign* a receipt they witnessed, upgrading its
evidence grade from self-reported to door-witnessed. Claimed is never
blended with verified: every receipt and every history carries its grade.

## Files
| File | What |
|---|---|
| `receipt.schema.json` | JSON Schema for one signed participation receipt |
| `event-taxonomy.json` / `.md` | 8 event types, required fields, completeness rule |
| `join-spec.md` | How each Dec-16 counter can / cannot join, forward-only |
| `privacy-consent.md` | Consent scopes, minimization, rotation, delisting, bans |
| `face-block-footer.yaml` | Machine-readable footer v3 snippet for every listing |
| `collector.py` | Stdlib-only prototype: keygen, emit, verify, history, tracker |
| `examples/synthetic-complete-history.jsonl` | 8-receipt synthetic exemplar, labeled |
| `milestone.json` | 0/100 tracker state, honest |
| `tests/test_collector.py` | Self-tests (sign/verify, chain, completeness, exclusion) |

## Evidence grades
1. `self-reported` — actor-signed only. Proves the keyholder claims it.
2. `door-witnessed` — an ARC door countersigned (check/exam/filing receipt id).
3. `independently-verified` — third party reproduced / downstream impl. verified.
A history's grade = the *lowest* grade among its required stages, stated
plainly. Independence (actor is not an ARC seat/publisher) is likewise
`claimed` until verified; the milestone counts only verified-independent.

## Completeness rule (complete history)
At least one receipt of each of the 8 event types, in causal order
(discover ≤ install ≤ apply-value ≤ failure ≤ evidence ≤ examination ≤
correction ≤ return), same actor pseudonym, valid signatures, unbroken
hash chain, `synthetic:false`. Exemplar strength: apply-value receipts
naming ≥3 distinct Value ids (tracked, not required for completeness).

## What this is not
Not analytics, not tracking pixels, not install telemetry, not a
requirement to use any instrument. Free use with zero receipts remains
fully supported. Downloads are retrieval events, never users; receipts
are voluntary acts, never inferred identity.
