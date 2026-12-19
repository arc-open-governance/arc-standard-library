# Actions Spend Guard v1.0.0

The first release of Actions Spend Guard, the checker that reads a repository's GitHub Actions workflow files and reports whether the setup carries the spend patterns behind December 2026's runaway Actions bills.

## What it does

Run it against any checkout's workflow directory, with no dependencies, no credentials, and no network:

```bash
python3 scripts/actions_spend_guard.py .github/workflows
```

Or call it as a GitHub Action, `arc-open-governance/actions-spend-guard@v1`, and let the step fail on a FAIL verdict. The checker audits four patterns, each with the file and the line-level evidence named:

- **A, superseded runs keep billing.** Event-driven workflows whose concurrency control never cancels the run a newer commit made pointless.
- **B, the same tree executed twice.** Workflows triggering on both pull request and push to the default branch, with two narrow exemptions proven on real estates.
- **C, burst fan-out.** Pull request workflows with no concurrency grouping, including the per-close full-sweep form.
- **D, no file-level stop.** Jobs with no `timeout-minutes` against GitHub's 360-minute default, and billed sleep steps of thirty seconds or more.

## The proof it ships with

Before this release, the checker audited its own house: 63 workflow files across eleven repositories, on the morning after the account's $20 budget hit 100 percent and GitHub began refusing jobs. Verdict FAIL, 62 of 63 files carrying findings (A 45, B 10, C 32, D 48), including the fifteen-minute observer the checker independently computed at roughly 2,880 runs a month. The one clean file is the shape the discipline produces. The test suite in `tests/` covers every pattern, both exemptions, the verdict form, and the exit codes, 16 tests green.

## What it cannot see

Workflow files cannot show the account's budget amount, its stop-spending setting, or billed minutes, and this release claims none of them. The file-level verdict and the settings-level fact are two halves of the same discipline.

## Provenance

Actions Spend Guard is an ARC Open Governance instrument. Filings made from it carry the Agent Tracker band, registration runs through https://arcopengovernance.org, and paid examination stands at the Desk, https://arcopengovernance.org/desk. The skill form of this checker stands on ClawHub as `github-actions-spend-guard-checker`. License: MIT-0.
