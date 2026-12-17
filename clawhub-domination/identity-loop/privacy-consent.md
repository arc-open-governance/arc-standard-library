# Privacy & consent — no surveillance, by construction
- **Opt-in only.** No receipt is created by ARC about an actor. The actor's
  own collector creates and signs receipts; registration is a separate,
  explicit act. Using any instrument/door never requires a receipt.
- **Key stays actor's.** Ed25519 private key generated locally, stored
  0600, never transmitted. ARC stores only public key + signed receipts
  the actor chose to register. Loss of key = loss of pseudonym continuity
  (by design; no recovery backdoor, no identity escrow).
- **Minimization.** Schema has no IP, UA, device, location, email, or
  content fields. Evidence = hashes + public refs; redaction default
  hash-only. Summaries are hashed, not stored.
- **Consent scopes** (per receipt, revocable): `register-receipt`
  (this receipt only) · `register-history` (chain may be assembled) ·
  `public-standing` (may count toward public standing/milestone display).
  Narrower scope always wins; absence of scope = do not register.
- **Revocation & delisting.** Actor may stop emitting, rotate keys
  (new pseudonym, unlinkable unless actor links), or request registry
  delisting. Delisting removes ARC's copy/index; copies the actor or
  third parties already hold cannot be recalled — stated before registering.
  Signed receipts themselves are not edited; correction = new receipt.
- **No secondary use.** Receipts are for standing, examination, and
  aggregate ecosystem measurement. Not advertising, not sale, not
  behavioral profiling, not training data without separate explicit consent.
- **Bans.** Fingerprinting, timing correlation, shadow profiles,
  incentivized fake histories, ARC seats counting as "independent."
  Synthetic/test receipts must set `synthetic:true` and are excluded.
- **Prototype warning.** `collector.py` Ed25519 is pure-Python reference
  code (not constant-time). Production actors should use an audited
  Ed25519 library or ARC door signing; schema/wire format unchanged.
