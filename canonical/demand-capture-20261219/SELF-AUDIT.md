# Self-audit — github-actions-spend-guard-checker against the house's own workflows

Run 2026-12-19, before filing. The instrument does not ship until it
has eaten its own cooking: the test corpus is the house's own estate,
the 63 workflow files inventoried in
~/workspace/actions-audit-20261219/AUDIT.md across the 11
workflow-holding repositories.

## Corpus (63 files, provenance per repo)

Read at current main on 2026-12-19 via ghpat snapshots
(.github/workflows prefix), except where the morning's migrations had
already deleted the file from main, in which case the pre-deletion
source was used and is named:

- Syzygy-research/Noetica-memory- (3): continuity-v0.1.yml (main);
  memory-observer.yml (pre-deletion source, main commit f3c5984f,
  blob 63728e61, read via the GitHub connector; deleted by PR #592);
  branch-cleanup.yml (deleted by PR #591; the audit records the two
  repo copies as byte-identical, and the surviving byte-identical
  copy in arc-open-governance/Consequential-reachability stands as
  the source).
- Syzygy-research/recursive-settlement (8): static-only, shell-guard,
  community-manifests, media-ingest, desktop-smoke (main);
  press-bridge.yml (migration lane's snapshot copy); live-watch.yml
  (pre-deletion source at main 374587c1 via the connector; deleted by
  PR #1589); branch-cleanup.yml (same byte-identical copy as above;
  deleted by PR #1587).
- Syzygy-research/Agentic-Org-Workflow (25), Syzygy-research/
  V2-VALIS-Platform (19), and one or two each from
  MVP-Governed-Machine-Action-Protocol, Review,
  -The-Valis-Field-Guide, VALIS-MGO, noetica-stt,
  Consequential-reachability, arc-standard-library: all at main.

## Result (full output: house-run.txt beside this file)

`ACTIONS-SPEND-GUARD: FAIL` — 63 files checked, 62 failing at least
one pattern, 1 passing. Findings by pattern: A (superseded runs keep
billing) 45, B (double execution after merge) 10, C (burst fan-out)
32, D (no file-level stop) 48.

The patterns the house actually lived on 2026-12-19, each flagged
from the files alone:

- memory-observer.yml — pattern A: "concurrency present but
  cancel-in-progress is not true; superseded runs queue and still
  execute; schedule '7,22,37,52 * * * *' fires ~2880 runs/month".
  The checker's computed firing rate independently reproduces the
  audit's ~2,880 runs/month estimate for the account's largest
  single burner. One correction to the fill brief, recorded plainly:
  the brief described the observer as having "no concurrency block";
  the source shows a concurrency group with cancel-in-progress:
  false. The checker flags it because the control that stops the
  billing is the cancel, not the group, and the evidence line says
  exactly which of the two the file carries.
- branch-cleanup.yml (all three copies) — patterns A, C, D: fires on
  every pull_request close with no concurrency grouping, each close
  starting an independent full repo-wide sweep; no timeout-minutes.
  (Pattern B was initially flagged and then exempted on inspection:
  its push trigger is path-filtered to the workflow file itself, so
  a merged code tree does not re-run it. The exemption is narrow and
  coded as such.)
- live-watch.yml — patterns A and D: concurrency group with
  cancel-in-progress false, and "billed idle time: sleep 150 inside
  run steps".
- press-bridge.yml — pattern A (hourly schedule, ~720 runs/month
  computed, cancel-in-progress false).

The clean pass: Syzygy-research/noetica-stt's deploy workflow,
dispatch-only with a job timeout, the shape the discipline produces.
A synthetic clean CI file (PR-only triggers, concurrency group with
cancel-in-progress: true, timeout-minutes set) also passes, exit 0,
verifying the PASS path on a file built to the standard rather than
merely failing everything it is shown.

## Cross-validation

The scanner is structural text analysis (no YAML dependency). Its
per-pattern results were cross-checked against an independent PyYAML
parse of the same 63 files: agreement on every file except three,
each resolved in the scanner's favor or by design. v2-valis/ci.yml
contains two concatenated workflow documents under duplicate `on:`
keys, which YAML silently collapses to the second; the scanner reads
both, and its pattern B finding stands on the first document (push to
main plus pull_request). The two remaining differences are the sleep
detector, which the YAML check did not model. One detector correction
came out of the cross-check: a 1-second poll sleep in a retry loop is
not billed idle time of consequence, so pattern D's sleep floor is
30 seconds, stated in the instrument.

## Reading of the result

62 of 63 failing is the estate as measured, not a broken checker:
this is the workflow estate that burned 5,127 minutes in nineteen
days against a $20 budget and ended the cycle with GitHub refusing
jobs at start. An instrument that passed this estate would be the
one not to ship.
