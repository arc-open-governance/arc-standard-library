# Good-first-issue drafts for arc-open-governance/actions-spend-guard

Drafted 2026-12-19 for seeding at creation. Each draft carries the label `good first issue` and is written to be picked up cold, with the relevant file named and the acceptance shape stated.

## 1. Report findings per job, not only per file

Pattern D currently reads a workflow file as a whole, so a file where one job carries `timeout-minutes` and a second job carries none reads as covered. Teach the checker to attribute the timeout check per job and report the job name in the evidence line. The change lives in `scripts/actions_spend_guard.py` (`audit_file`), the scanner stays standard-library only, and the existing suite in `tests/` gains one fixture per shape: both jobs covered, one job covered, neither covered. Acceptance: the new fixtures pass, the recorded house self-audit verdict (FAIL, 62 of 63) still reproduces on the same corpus, and the evidence line names the uncovered job.

## 2. Add a SARIF output mode

The checker prints text findings, which a person reads well and a platform reads not at all. Add a `--format sarif` flag that emits SARIF 2.1.0 for the same findings, so a repository can upload the result with `github/codeql-action/upload-sarif` and watch findings land in its Security tab as code-scanning alerts. The default text output and the verdict form stay byte-identical without the flag. Acceptance: the SARIF validates against the 2.1.0 schema, one rule stands per pattern (A, B, C, D), and each result carries the file path and the evidence string as its message.

## 3. Weight scheduled findings by runner operating system

Scheduled pattern A findings rank by computed runs per month, and that ranking treats every minute alike. GitHub bills macOS minutes at ten times the Linux rate and Windows at twice, so a macOS watcher firing 300 times a month can outspend a Linux watcher firing 2,880. Read the `runs-on` labels of the scheduled workflow's jobs and carry the multiplier into the evidence line. Acceptance: a fixture with `runs-on: macos-latest` on the memory-observer shape reports the weighted figure, Linux fixtures keep their current numbers, and mixed-OS files report per-job lines rather than a blended guess.

## 4. Build a public corpus of estates that should pass

The checker's proof corpus is our own estate, which fails 62 of 63 by design of the story. A public `fixtures/` directory of real-world-shaped workflow files that should PASS, contributed under the repo's MIT-0 license, would let every future change prove the PASS path against more than one clean shape. Seed it with the shapes already in the test suite, then take contributions: dispatch-only deploys with timeouts, grouped pull request suites with cancellation, path-filtered housekeeping. Acceptance: the directory stands with at least six passing fixtures, a README inside it explains what makes each shape clean, and CI runs the checker over the directory expecting PASS.

## 5. Read reusable workflow calls for fan-out the caller file hides

A job that calls a reusable workflow with `uses:` fans the estate's cost into another repository's files, and the caller file alone shows only the call. Document, as a design note first and code second, what a caller-side reading can honestly claim: the call exists, its trigger posture is visible, and the callee's own patterns are not. The deliverable for this issue is the design note in the repo (a `docs/` page) stating the claim boundary, plus one fixture pair (caller and callee) with the expected findings written down. Code follows only if the note convinces a maintainer the claim stays honest.
