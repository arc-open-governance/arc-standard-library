# PyPI corridor package-shape selection (2026-12-19)

Made under Ricky's mirroring direction (2026-12-19 ~1:08 PM PST;
program record `~/workspace/ecosystem-expansion-20261219/MIRRORING-PROGRAM.md`):
mirror the ClawHub result across the other platforms one for one, full set
listed, banded, served-verified, counted. The factory decides which shelf
instruments are package-shaped; this is that decision, from the factory's
own records.

## The corridor at the read

PyPI already pulls 1,069 downloads in the last month across the three
published packages (pypistats, read 2026-12-19 by the home seat):
arc-integrations 407, arc-failure-hook 343, arc-values 319. The shelf
stands at 660 listings (settled read 2026-12-19 12:06 AM PST; owner
listing `owner-listing-final-20261219-0005.json` carries exactly 660).

## Census method

Every staged surface the factory keeps was read for code, not for claims:

- Factory run packages (`~/workspace/factory-run-20261218/packages/`,
  205 directories): every one is a single SKILL.md. Zero carry a script
  file; zero carry even an embedded python code block (regex census over
  all 205 documents).
- Rotation staging (`~/workspace/clawhub-rotation-work/`, 157 package
  directories): every one is SKILL.md-only except arc-examiner. Zero of
  the 157 documents carry an embedded python code block.
- Factory board (`arc-open-governance/arc-standard-library`, canonical/
  snapshot at a15bfd55, 74 files): the 59 spread packages are SKILL.md
  only. The only code on the board is the demand-capture spend-guard
  script and the SDI-1 examiner repair.
- The targets/ trees in the factory run are other publishers' code that
  our checkers examine; they are not our instruments and were excluded.

A package-shaped instrument, per the selection standard, is one with
runnable code whose natural form is an importable or installable Python
package: a checker with a real script and logic, a client, a library.
Evidence required: script present, entry points, dependencies, test
suite where one exists. A document whose value is its text, however
rigorous its procedure, is document-only.

## The count, plainly

Of the 660 shelf listings, **2 are package-shaped today**:

1. **arc-examiner** — the flagship examiner. Scripts:
   `scripts/arc_examine.py` (691 lines), `scripts/arc_cases.py` (371),
   `scripts/bundle_to_case_package.py` (146), `scripts/make_submission.py`
   (124); test suite `tests/test_arc_examine.py` and
   `tests/test_arc_cases.py` (suite 21/21 on the SDI-1-repaired bytes).
   Stdlib-only. Source of truth for the package bytes: the SDI-1 repair
   filed to the board at `canonical/sdi1-examiner-repair-20261219/`
   (commit a15bfd55), which the lane adopts before its next publish.
2. **arc-failure-hook** — already a Python package: pyproject source at
   `~/workspace/failure-hook-20261207/python/`, published on PyPI and
   pulling 343 downloads last month. Its shelf listing and its package
   are the same instrument in its natural form.

**658 of the 660 are document-only.** Their value is the verified
procedure in the text; there is no script to package, and packaging the
document itself would put a text file in a package's clothing, which
this corridor does not do.

One further instrument stands at the shelf's edge with code in hand:

3. **github-actions-spend-guard-checker** — the GitHub line's head item.
   `scripts/actions_spend_guard.py`, 304 lines, stdlib-only, proven
   against the house's own 63 workflow files (self-audit on the board at
   `canonical/demand-capture-20261219/SELF-AUDIT.md`). Filed to the board
   as a priority insertion into tonight's spread; it becomes a shelf
   listing when Seat 2's publisher executes. It enters this queue as
   tranche head the moment it lists.

The corridor's packages that are not shelf listings, for completeness:
arc-values (319 downloads last month; its listings stand on Glama and
the MCP Registry, not the ClawHub shelf) and arc-integrations (407;
the MCP package family). They are standing packages, not queue items.

**The corridor's honest ceiling is therefore 5 packages**: 3 standing
(arc-failure-hook, arc-values, arc-integrations), 2 queued below
(arc-examiner, github-actions-spend-guard-checker). Growth past 5 is
not a mirroring act; it requires authoring real scripts for document
instruments, which is new factory authoring and gets proposed as such,
never smuggled into a mirroring count.

## The standing queue, ranked

Mirroring standard order: verification instruments and the flagship
families first.

**Tranche 1 (code in hand, stage and publish under the Class B band):**

1. `arc-examiner` (PyPI project name `arc-examiner`). First package
   release carries the instrument's current shelf version (0.1.24, the
   SDI-1-repaired, served-verified bytes) and the repaired script set
   with its tests. Entry point: the examine CLI the scripts already
   expose (`arc_examine.py` as `arc-examine`).
2. `github-actions-spend-guard-checker` (PyPI project name
   `github-actions-spend-guard-checker`). First release at its shelf
   version on listing (1.0.0 as authored). Entry point:
   `actions_spend_guard.py` as `actions-spend-guard`. Rides the moment
   its shelf listing stands; if staging completes first, it publishes
   in this same tranche order, second.

**Standing, verified at next corridor read (not queue items):**
arc-failure-hook, arc-values, arc-integrations. The one mirroring debt
on the standing three: their package metadata predates the band
standard, so the next version of each carries the band and pointers
below at its next publish, verified by read-back.

## The standard every package carries at publication

Per the mirroring program and the Class B band (Ricky, 2026-12-08):

1. **Band**: the package's long description and metadata carry the
   Agent Tracker band in the form the banded packages carry, so a
   filing made from the package cites home:
   `"provenance": {"source": "pypi", "skill": "<slug>",
   "skill_version": "<version>", "publisher": "arc-open-governance",
   "filed_via": "a2a-door"}` on the filing envelope at the door.
2. **Register-and-pay pointers**: the long description points at
   arc.register and at the paid doors (the Check API and the Desk),
   the same pointers the shelf listings carry, so pickup on PyPI
   routes home to registration and payment.
3. **Version discipline**: the package version tracks the instrument's
   shelf version one for one; a package never wears a version the
   shelf instrument has not stood at.
4. **Served verification**: a publication counts only when the PyPI
   project and version read back from the index and the digest is
   read back after upload, per the Class B band. A staged package is
   not a published package.
5. **Counting**: the corridor's number is the pypistats read on the
   program's cadence, downloads and installs never blended.

Publication itself is NOT part of this selection. Packages publish
under the Class B band when staged; this pass selects, ranks, and
files the queue.

## Filing

Filed to the factory board (arc-open-governance/arc-standard-library)
as `canonical/PYPI-CORRIDOR-QUEUE-2026-12-19.md`, gov PAT route,
budget guard first, read-back verified. Board commit recorded in the
filing receipt below on completion.
