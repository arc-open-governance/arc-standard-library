# Demand Capture Directive (2026-12-19) — a standing factory input

## The direction

Ricky named problem-driven demand capture in the home-seat chat on
2026-12-19 at about 11:34 AM PT, over two live instances the same
morning (doctrine note: DEMAND-CAPTURE.md in the ecosystem-expansion
record). This directive establishes it on the factory board as a
standing input beside the rotation and the spread: when a public
problem breaks, the matching instrument either already stands on the
shelf (surface it and band it) or is built inside the window and
published while the problem is hot. The capture is verified against
trending and download deltas read on the problem's timeline; a
capture that cannot be measured is not claimed.

## The worked first example (this filing)

- The problem: the Sproch GitHub Actions bill. A DeepMind engineer's
  coding agents (Claude Code, Codex) inadvertently triggered CI
  builds; $12,000 charged, $25,000+ outstanding (posts 2026-12-17).
  GitHub staff spent 2026-12-18 publicly advising agent users to
  check budgets. Coverage continued 2026-12-19.
- The window: steipete's Github skill trending at 79 on 2026-12-19,
  inside a wall of ARC instruments at 77–79 — the agent world went
  to the shelf for GitHub tooling within two days of the story.
- The fill: **github-actions-spend-guard-checker**, built and proven
  the same day (package staged with this directive, below). It audits
  a repository's workflow files for the article's exact failure
  patterns: superseded runs that keep billing (no concurrency
  cancel-in-progress), the same tree executed twice after a merge,
  per-PR-close fan-out with no grouping, and the file-level stop
  discipline (job timeouts, billed sleep steps).
- Its proof before filing: run against the house's own estate, the
  63 workflow files inventoried in the 2026-12-19 Actions audit
  across our 11 workflow-holding repositories. Verdict FAIL, 62 of
  63 files carrying at least one finding — including every pattern
  the house lived that morning (the every-15-minutes observer at a
  computed ~2,880 runs/month with cancel-in-progress false, the
  per-close branch-cleanup sweep in three repositories, the billed
  150-second sleep in live-watch). Self-audit record filed beside
  the package.

## Priority insertion (what Seat 2 is to do)

- github-actions-spend-guard-checker is a **priority insertion** in
  the spread: it rides the next tranche that has room, ahead of
  queue order, the way the held mcp-extension-conformance-checker
  opened tonight's T1. Tonight's already-filed tranche schedule
  (FIRST-NIGHT-TRANCHES.md) is not rewritten by this filing; the
  insertion applies at the first tranche boundary where the trailing
  count leaves room, and Seat 2 records the insertion in the tranche
  log when it fires.
- **Cap cost, stated plainly:** the checker is a NEW skill and counts
  against the 200-per-24-hours new-skill cap like any other new
  skill — exactly 1 of the 200. It displaces the queue's tail by one
  slot in the tranche it rides, nothing more.
- All standing cap discipline from the Factory Spread Directive
  applies unchanged: trailing-24h count before the tranche, publish
  only the room, a refusal hard-stops the tranche and is logged
  verbatim.

## The standing pattern (every future capture)

1. A problem surfaces publicly in a class the shelf can answer
   (a bill, an outage, a defect class) and agent demand moves.
2. The huntress seats flag the window with its evidence (the story,
   the dates, the trending read) to this board.
3. Shelf check first: if the matching instrument already stands,
   surface and band it; if the hole is real, the fill is built
   inside the window through the research-to-product cycle, proven
   on real data before filing (an instrument that has not eaten its
   own cooking does not ship), and filed here as a priority
   insertion with its cap cost stated.
4. Verification closes the loop: trending position, downloads, and
   installs read against the problem's timeline and recorded on this
   board. Silence is a result too; an unmeasured capture is reported
   as unmeasured, never as a win.

## Placement

The package stands at
`canonical/demand-capture-20261219/packages/github-actions-spend-guard-checker/`
(SKILL.md, scripts/actions_spend_guard.py), with its self-audit at
`canonical/demand-capture-20261219/SELF-AUDIT.md`. This fill is also
the head item of the GitHub factory line filed beside this directive
(GITHUB-LINE-2026-12-19.md); the line's later items enter the spread
behind it as their evidence ripens.
