# Flagship candidate bundle: actions-spend-guard

Filed to the factory board 2026-12-19 by the factory lane, under Ricky's GitHub focus direction and the fastest-growing-repo goal. Ricky picked the spend-guard repo, sharp and new, over the standard library on 2026-12-19 (~1:49 PM PST). This bundle is the complete staged tree for that pick, ready to execute the hour a creation route opens.

## The pick and the name

- **Repository:** `arc-open-governance/actions-spend-guard`, public.
- **Description (carries the register-and-pay pointers):** "Find the CI spend patterns before the bill does. Audits GitHub Actions workflows for superseded runs that keep billing, double execution after merge, burst fan-out, and missing file-level stops. An ARC Open Governance instrument. Register and file at arcopengovernance.org; paid examination at arcopengovernance.org/desk"
- **Topics:** the ten in `staging-docs/TOPICS.md` beside this file.

## What stands in the tree

Under `tree/`, at the exact paths the new repository root will carry:

- `action.yml` — the composite GitHub Action form of the checker. It runs the same checker bytes against the calling repository's workflow files, sets `verdict`, `files-checked`, and `files-failing` outputs, lands the findings in the step summary, and fails the step on a FAIL verdict by default. Report-only mode stands behind `fail-on-finding: "false"`. A usage error fails in every mode.
- `scripts/actions_spend_guard.py` — the checker itself, byte-identical to the board-filed package copy (board commit 05621b10; SHA-256 9113a7cc302bbdb4b00bcee82160d31498e65333e36efb25e03f8b64cd96112f). Standard library only.
- `tests/test_actions_spend_guard.py` — the suite written for this form: 16 tests, all green, covering every pattern, both pattern B exemptions, the verdict form, the exit codes, and the cron estimator.
- `README.md` — the hero README: the one-command run, the Action usage, the house's own 62-of-63 failure read as the receipts story, the four patterns in plain language, the limits stated honestly, the Agent Tracker band, and the register-and-pay pointers.
- `LICENSE` — MIT No Attribution (MIT-0), matching the skill form's license.
- `examples/spend-guard.yml` — a worked consumer workflow that itself passes the checker.
- `.github/workflows/ci.yml` — the dogfood CI: it runs the test suite and then runs the Action against this repository's own workflows on every pull request. It passes the checker.

Under `staging-docs/`: the topics list, the social-preview brief (the image is a later design pass), five seeded good-first-issue drafts, and the drafted v1.0.0 release notes.

## Reproduction evidence

The action's core command, run from this tree's own copy against the house's 63-file corpus (rebuilt 2026-12-19 from the self-audit's recorded provenance, with the memory-observer blob verified against the audit's recorded blob SHA 63728e61), reproduces the recorded self-audit run exactly: every FINDING and FILE line identical, verdict `ACTIONS-SPEND-GUARD: FAIL`, 63 files checked, 62 failing, findings A 45, B 10, C 32, D 48, exit code 1. The full record stands at ~/workspace/ecosystem-expansion-20261219/GITHUB-ACTION-FORM.md.

## The creation route, verified, and the exact unblock

Every route this seat holds was tried or read on 2026-12-19:

- The GitHub connector App's `create_repository` tool, called with organization arc-open-governance, returned **403 "Resource not accessible by integration"**: the App installation does not hold repository-creation (administration) permission on the organization.
- Both lane PATs (site and gov) ride the fixed-command helper `ghpat.py`, whose command set carries no repository creation, and a fine-grained PAT scoped to selected repositories cannot mint a new repository into its own scope in any case.
- The `gh` CLI on this seat is not authenticated.

**The unblock is one plain action by Ricky or an org owner:** create the empty public repository `actions-spend-guard` under arc-open-governance (no README, no license, no .gitignore, so the creation commit lands clean), or grant the Muse GitHub App administration permission on the organization. The moment the empty repo exists, this lane pushes the tree as the creation commit, seeds the five good-first-issues from the drafts, sets the topics, and cuts release v1.0.0 from the drafted notes, verifying each by read-back. Repo creation is the only step in the chain this seat cannot execute; every later step has a route (the App's push_files and issue_write for content and issues, with topics and the release to be confirmed against the new repo's access on the day).

## Execution checklist for the creation hour

1. Create the empty public repo (owner action above).
2. Push `tree/` as the creation commit on main; read back every file by blob and count against this bundle.
3. Set the description exactly as above (if it was not set at creation) and the ten topics.
4. Seed the five good-first-issues from `staging-docs/GOOD-FIRST-ISSUES.md`, labeled `good first issue`.
5. Cut release v1.0.0 at the creation commit with `staging-docs/RELEASE-NOTES-v1.0.0.md` as the notes, published rather than draft.
6. Verify from the public API: repo public and reachable, README rendering, release standing published, topics present, issues open.
7. Stand the Action's moving major version tag (`v1`) so `uses: arc-open-governance/actions-spend-guard@v1` resolves. The release itself creates the `v1.0.0` tag; the moving `v1` tag is one extra owner action in the same sitting, because no lane tool creates tags.
