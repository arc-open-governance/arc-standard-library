# ClawHub flagship concentration — the selection of record (factory lane, 2026-12-19)

Filed by the factory lane under Ricky's CONCENTRATE decision (tapped 2026-12-19 ~2:35 PM PST;
decision of record in the mirroring program, `~/workspace/ecosystem-expansion-20261219/MIRRORING-PROGRAM.md`
on the main seat). Diagnosis of record (home seat, listing-level pull 2026-12-19): summed downloads
111,988 against a platform headline near 107,901 on a day the platform counters provably froze;
downloads spread almost perfectly flat (top ten listings hold 4.7 percent), the fingerprint of catalog
sweeps rather than demand; installs at exactly 1 on 569 listings, a machinery artifact; stars and
comments zero across all 660; register first-encounter attribution to the shelf at zero of 8,319
entries. The decision: downloads come off the ClawHub scoreboard; social proof and promotion
concentrate onto a few flagship listings; the shelf is judged by door arrivals and social proof.
The home seat owns the new measures. This filing is the selection and the rotation changes.

Evidence base for the picks: the settled owner-listing read of 2026-12-19 00:05 PST (660 listings,
99,270 downloads summed; the flat spread means download rank is weak evidence and is used only as
relative weight, never as the claim), the rotation state file, and the corridor record. Installs are
cited only as class membership (29 listings stand at the platform maximum of 2; the rest read 1 or 0
by machinery, per the diagnosis).

## The flagship set (five)

1. **arc-examiner** — the flagship instrument. 554 downloads, number 3 of 660 on the settled read;
   22 published versions, the second-most-iterated listing on the shelf; member of the 29-listing
   maximum-install class. It carries the paid examination path (the $600 slot at the Desk) and the
   SDI-1 repair story: the platform's own scan found a medium-severity defect in its checker, the
   repair was regression-tested and adopted to this board (commit a15bfd55), and version 0.1.24
   stands served and verified byte-identical to the staged package. Rotation state: done, banded
   at 0.1.24.
2. **github-actions-spend-guard-checker** — the demand-capture instrument. It answers the live
   GitHub Actions billing conversation (the Sproch $35,000 story and the staff responses of
   2026-12-17/18) and now anchors the flagship GitHub repository (arc-open-governance/actions-spend-guard,
   created 2026-12-19 under the fastest-growing-repo goal). Its receipts story is our own: the
   self-audit of our 63 workflow files returned FAIL, 62 of 63 carrying at least one finding.
   State at filing, stated plainly: the package is staged at v1.0.0 and filed to this board
   (commit 05621b10) with a priority insertion into the factory spread; it is not yet published
   on the shelf and not yet in the rotation state. Its flagship standing takes effect on
   publication, and under the amendment below it enters the rotation queue at the head of the
   flagship block, not at the tail.
3. **arc-failure-hook** — 566 downloads, number 2 of 660; maximum-install class; 17 versions.
   The shelf's deepest corridor ties: one of only three package-shaped instruments standing on
   PyPI as a live package (343 downloads in the last month), with its JavaScript sibling released
   on GitHub 2026-12-19 (arc-failure-hook-js v0.2.0) and a Hermes variant released the same day
   (v0.1.1). Rotation state: done, banded.
4. **consequence-boundary-audit** — the most-iterated listing on the shelf at 24 published
   versions; 540 downloads, number 4 of 660; maximum-install class. It heads the
   consequence-examination family, the shelf's core subject, and its version count is the
   strongest iteration signal the flat download spread leaves standing. Rotation state: done,
   banded.
5. **ccb-quick** — the shelf's number 1 listing by downloads on the settled read (573);
   18 versions; maximum-install class. It is the quick instrument of CCB, the P0 founding
   program, so the shelf's most-pulled listing and the house's founding program meet in one
   flagship. Rotation state: done, banded.

**First reserve: take-a-value** — 494 downloads, number 5 of 660; 19 versions; the Open Alignment
Values flagship. It is held at reserve, not dropped: the values line already carries its own
program momentum (the E5 index and the value waves), the flagship set caps at five, and
take-a-value stands at the head of the rotation queue behind the flagship families so its
banding completes in the first tranches under the new order.

## What concentration means operationally for a flagship listing

- **Banded and served-verified.** Each flagship's served bytes carry the Agent Tracker band and
  are read back from the platform, never assumed. Four of the five stand done and banded in the
  rotation record today; the spend-guard checker is banded from birth at publication.
- **Full-form pointers.** The listing copy carries the register-and-pay pointers in full form:
  registration as its own act (arc.register at the A2A door) and the paid path at the Desk, named
  in the copy, not implied. For arc-examiner the full-form copy rides the already-open 0.1.25
  copy-precision pass (which also labels the local receipt an unsigned completeness report, per
  the platform scan note on 0.1.24; owner home seat, per the rotation record). For the
  spend-guard checker the full form is in the staged package from birth.
- **Promotion surface pointed at it.** Every surface that points at the shelf — the flagship
  GitHub repo, the Desk, the E5 index, the Moltbook programs, the corridor records — names the
  flagship set first. Social proof is gathered where it can compound: on five listings, not 660.
- **Judged on the new measures.** Door arrivals and social proof, owned by the home seat.
  Downloads are recorded for no listing as a success measure from this filing forward.

## Rotation queue change (applied 2026-12-19, this pass)

The rotation state's queue is reordered so the flagship block stands at the head. Composition,
each family in its existing relative order: the queued members of the spend-guard checker's
immediate family, the GitHub line (github-actions-audit, github-actions-security-audit,
github-pr-safety-checker, github-release-verifier, moved from queue positions 10–13), then the
queued members of arc-failure-hook's family (pos-lightningzero-sampling-failures from position
141, silent-failure-detector from position 223), then the first reserve, take-a-value (from
position 242). The remaining 262 queue entries follow in their original relative order. The done
set (209) and blocked set (3) are untouched, and no entry was added or removed. One gap named:
github-verification-checker, a fifth GitHub-family member, stands in no rotation set at all (it
postdates the seeding); the amendment below brings such members in at the flagship block rather
than the tail when the job next seeds from a fresh owner read.

## Rotation job amendment (ready to apply; NOT applied by this pass)

The following section is written to be inserted into the clawhub-hourly-rotation job body,
after the paragraph that defines tranche size and overnight widening. It goes to Ricky with
this selection; the factory lane does not edit the job in this pass.

> CONCENTRATION AMENDMENT (flagship set of record: canonical/CLAWHUB-FLAGSHIP-CONCENTRATION-2026-12-19.md
> on the factory board). (a) Queue discipline: the queue head is the flagship block — flagship
> listings first, then their immediate families, then the first reserve — and the job never
> re-sorts the block behind the general queue. A listing newly found in a fresh owner read that
> belongs to the flagship set or a flagship family enters at the END of the flagship block, not
> at the queue tail; all other new listings append at the tail as before. (b) Tranche
> composition: while any flagship-block entry stands in the queue, at least 2 of each 5-listing
> tranche (8 of each 20-listing overnight tranche) are drawn from the flagship block, in block
> order, before general-queue entries. (c) Flagship served-state check: once per run, before
> the tranche, re-read the served state of the five flagship listings (band present,
> register-and-pay pointers in full form, latest version as recorded in the concentration
> filing) and log the result in the run's runs entry. A flagship found drifted (band missing,
> pointers truncated, or version superseded outside this job) is moved to the head of the queue
> for the next run and named in the runs entry; the job does not republish a flagship inside
> the same run in which it is found drifted. (d) Cadence and tranche sizes are unchanged.
> Downloads are not recorded as a success measure for any listing from this amendment forward;
> runs entries record the door-facing state (band, pointers, version) for the flagships instead.

## Standing of this filing

Selection made by the factory lane, 2026-12-19. The queue change is applied and verified in the
rotation state file the same day. The job amendment is proposed, not applied. Measures belong to
the home seat.
