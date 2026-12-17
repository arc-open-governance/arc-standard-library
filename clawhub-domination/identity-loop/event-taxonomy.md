# Event taxonomy — 8 stages

| # | Event | Meaning | Required | Grade ceiling |
|---|---|---|---|---|
|1|`discover`|Actor found an ARC instrument (search, shelf, referral).|instrument.slug|self-reported|
|2|`install`|Actor installed the instrument (logged-in install counts for trending).|instrument.slug, instrument.version|self-reported|
|3|`apply-value`|Actor applied one or more Open Alignment Values in real work.|value_ids|door-witnessed if check door countersigns|
|4|`failure`|A failure/defect was identified (by instrument, actor, or examination).|outcome.failure_class|door-witnessed|
|5|`evidence`|Evidence was submitted (hashes/refs; content stays with actor unless filed).|evidence.hashes|door-witnessed|
|6|`examination`|Independent examination received (free bench or named exam).|links.examination_ref|door-witnessed|
|7|`correction`|Correction incorporated in response to examination/failure.|links.related_receipt_ids|independently-verified|
|8|`return`|Actor returned to use the instrument again after correction.|instrument.slug|door-witnessed|

Complete history = ≥1 of each, causal order, same pseudonym, valid signatures, unbroken hash chain, synthetic excluded. See README.
