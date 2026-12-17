# ARC Retry Guard — limitations

- Demo ledger is in-memory and single-process; production needs a durable shared store.
- It cannot make a non-idempotent downstream API idempotent — it gates your side.
- Key design is yours: keys must be stable per intended action, not per attempt.
- Claimed is never blended with verified; tier Listed until evidence (signed receipt / examination) exists.
