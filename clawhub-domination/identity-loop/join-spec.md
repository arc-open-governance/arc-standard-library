# Join spec — counters to participation histories (forward-only)
Baseline Dec 16, 2026. Rule: **no retroactive identification.** Aggregate
counters stay aggregate forever. Joins happen only where an actor
voluntarily presents a receipt / actor_id at a door, from now on.

| Counter | Value | Joinable? | Mechanism (voluntary) |
|---|---:|---|---|
| Downloads | 19,294 | **Never** | Retrieval events, ~37% automated at audit; no actor data exists or may be inferred |
| Reported installs | 209 | Forward, self-registered only | Face-block/first-run offers optional receipt registration; platform counter unchanged |
| Examination calls | 306 | Door-witnessed | Exam MCP may accept optional actor_id + receipt_id, countersign examination receipt |
| Free checks | 28 | Door-witnessed | Check door already issues signed receipt; actor may bind it to pseudonym |
| Door actors | 13 | Pseudonymous upgrade | Existing door pseudonyms may link to actor_id only by actor-signed link receipt |
| Filings | 2 | Door-witnessed | Filing receipt id referenced in examination/correction receipts |
| Verified downstream impls | 13 | Independently-verified | Verification record refs correction receipt; grade upgrade, not identity merge |

## Join keys (only these)
- `actor_id` = sha256(actor Ed25519 public key)[:32] — pseudonym.
- `receipt_id` (uuid) + hash chain `prev_receipt_hash`.
- `door_receipt_id` / `examination_ref` issued by ARC doors.
Explicitly banned join keys: IP address, user-agent, device fingerprint,
timing correlation, download/install timestamps matched to door events,
email/account identity unless actor separately and explicitly links it.

## Pairwise pseudonyms
An actor may use one key per instrument/territory. Histories then join
only if the actor publishes a signed link receipt between pseudonyms.
Default collector = one key; pairwise = `--key` per context. Unlinkability
is a feature; milestone counts histories, and linked pseudonyms of one
actor count once when linkage is actor-published.

## Counting rules
- Complete history: see README completeness rule.
- Milestone numerator: verified-independent, complete, synthetic=false.
- Self-reported / independence-claimed histories reported separately,
  never blended into the milestone count.
- Duplicates: same actor + same instrument + same failure = one history
  unless a later return→failure cycle opens a new one (new chain segment
  referencing the prior history's final receipt).
