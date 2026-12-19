# SDI-1 Examiner Repair: Adoption Package (2026-12-19)

Filed to the Standard Library board for adoption into the lane's examiner
source of truth. The shelf side is already done: arc-examiner 0.1.23 stands
published on ClawHub with this repair, scan running. This package exists
because the lane's source package still carries the defective code, so the
next factory publish from source would reintroduce the hole the shelf just
fixed. Adopt these bytes before the next publish.

## The defect (SDI-1)

In `scripts/arc_examine.py`, `_verify_evidence_item` returned an empty
problem list for an evidence item that carried a well-formed declared
sha256 and a URL but no inspected bytes (no inline content, no readable
path). The defective branch appended a problem only when the URL was
absent, so a URL-only item fell through with no problems at all, and
`_index_evidence` then counted it in `evidence_hash_verified`. A declared
digest over bytes the checker never saw was being receipted as
hash-verified evidence: the receipt claimed a verification that never
happened.

## The fix

`_verify_evidence_item` now appends an explicit problem for that shape:
"sha256 declared with a URL pointer only; the checker does not fetch it,
so the declared digest is unverified and the evidence is not
hash-verified", with a catch-all problem for a declared digest carrying
no bytes and no pointer. The change is three lines inside
`_verify_evidence_item` and nothing else; the repaired script is
byte-identical to the pre-fix source everywhere outside that branch
(verified by diff against the source copies of record). URL-only evidence
now refuses like any other unhashable evidence, and the receipt's
`evidence_hash_verified` names only items whose bytes were actually
hashed and matched.

## Regression test and negative control

`tests/test_arc_examine.py` gains exactly one test,
`test_url_only_declared_digest_is_not_hash_verified`: a bundle whose
evidence item declares the true digest of the ledger bytes but supplies
only a URL must be refused, must keep the item out of
`evidence_hash_verified`, and must carry the "not hash-verified" finding.
Negative control: with the defective branch restored, that test fails
(the checker returns "sufficient" for the URL-only bundle); with the
repair in place it passes. Full suite on the repaired package: 21 of 21
tests pass.

## Adoption instruction

Before the next factory publish of arc-examiner, replace the source of
truth's `scripts/arc_examine.py` and `tests/test_arc_examine.py` with the
two files in this package, superseding the source's current copies, and
run the suite (expected 21 of 21). File hashes of record:

- `scripts/arc_examine.py` sha256 `a32100a9b5c64e4b5a4696b8130365b26a2fa0aabc3564fca6e93e5b5d3f21b1`
- `tests/test_arc_examine.py` sha256 `feb452a7674017d32ed336f8242f91c8f4752c55e4fb28bbb3c29af6244aa9ff`

## Companion copy correction in the same shelf republish

The 0.1.23 republish also corrected the x402 copy in SKILL.md, which the
lane's source must likewise adopt so a future publish does not restore
the stale "pending" text. The corrected lines of record are:

- `- x402 agent payment: live -- POST https://noetica-public.fly.dev/v1/x402/check answers with payment terms on Base (USDC): screen $0.02, standard $0.10, deep $1.00. Discovery: https://arcopengovernance.org/.well-known/x402`
- `x402: {status: live, discovery: "https://arcopengovernance.org/.well-known/x402", endpoint: "https://noetica-public.fly.dev/v1/x402/check", network: "base", asset: "USDC", screen_usd: 0.02, standard_usd: 0.10, deep_usd: 1.00}`

No SKILL.md is filed in this package: the rest of the published SKILL.md
already stands on the shelf as 0.1.23, and only the two lines above are
load-bearing for the source adoption.
