# Factory Spread Directive (2026-12-19)

## START-NOW AMENDMENT — 2026-12-19 ~4:50 PM PT (read this first)

Ricky's word, 2026-12-19 ~4:50 PM PT: the wave begins now, not at
midnight. The platform's new-day counter has already rolled, so the cap
window is open this hour and the spread does not wait. Seat 2 fires
Tranche 1 immediately on reading this amendment, in the 5 PM PT hour,
then hourly on the re-timed schedule in
`canonical/spread-20261219/FIRST-NIGHT-TRANCHES.md` (T1 ~5 PM PT today,
T8 at 2026-12-20 00:00 PT). Composition and order are unchanged, and
the priority insertion `github-actions-spend-guard-checker` rides
Tranche 1 as its ninth item, cap cost 1, exactly as filed in
`canonical/DEMAND-CAPTURE-DIRECTIVE-2026-12-19.md`.

Measured headroom (fresh owner read, 2026-12-19 4:50 PM PT /
2026-12-20T00:50Z, both listing routes, snapshot saved on the home
seat): 660 listings, unchanged against the settled census. New skills
created since the platform day rolled at 2026-12-20T00:00Z: 0 — the
full 200 stands open on the calendar reading. On the rolling reading
the cap discipline below phases against, the trailing-24-hour count
is 191, every one created 2026-12-19 00:50Z–06:02Z and none in the
last 6 hours: room 9 at this minute, and those 191 age out between
2026-12-20T00:50Z and 06:02Z (about 36 per hour), so the rolling room
also clears the full 60-skill spread across the tranche hours. The
cap discipline below still governs every tranche: count before
firing, publish only the room, carry the rest forward, and a refusal
hard-stops the tranche. Tranche 1's answer from the platform is the
discriminating observation the mechanics section below calls for:
record which model, rolling or calendar, the outcome fits.

## The direction

Ricky approved the ClawHub overnight fix by tap in the N-001 side chat on
2026-12-19 at about 9:18 AM PT, relayed by the home seat. The diagnosis on
record: overnight downloads fell to about 800 per hour from an evening rate
of about 3,200 per hour because the platform's cap of 200 new skills per
24 hours was spent on 2026-12-18, leaving the shelf with zero new arrivals
overnight (rotation version bumps only). The rotation half of the fix is
done by the home seat. This packet is the factory half.

## What Seat 2 is to do

- Spread new-skill publishing across the full 24 hours at about 8 new
  skills per hour, around the clock, starting tonight (the night of
  2026-12-19 into 2026-12-20), so no window runs dry of fresh arrivals.
- The first night clears the staged backlog carried in this packet:
  59 packages under `canonical/spread-20261219/packages/`, laid out in
  `canonical/spread-20261219/FIRST-NIGHT-TRANCHES.md`. Tranche 1 fires at
  2026-12-20 00:00 PT and opens with mcp-extension-conformance-checker
  (authored and banded in full on 2026-12-18, refused by the cap that
  evening, held ready). Behind it, the 58 authored-but-unsubmitted
  counterpart instruments from the 2026-12-18 factory run keep
  head-of-queue priority in remaining.json order, 8 per hour, clearing
  by about 07:00 PT.
- After the backlog clears, keep the roughly 8-per-hour spread as the
  standing pattern for the factory's ongoing new-skill flow (the
  canonical pools, in canonical-manifest order) instead of firing the
  day's 200 in one burst.

## Cap discipline (phased against a rolling window)

- Before each tranche, count the account's new-skill submissions in the
  trailing 24 hours across ALL streams (factory, waves, counterpart
  runs; rotation version bumps are exempt, see the mechanics below).
  Publish only the room: 200 minus the trailing count, holding a small
  margin. If the room is smaller than the tranche, publish what fits,
  head-of-queue first, and carry the rest to the next hour.
- A rate-limit refusal is a hard stop for that tranche. Record it with
  its timestamp and the verbatim error; never retry inside the hour.
- Log every tranche on this board: time, slugs, the trailing-24-hour
  count before the tranche, outcomes, and any refusal. Tonight's log is
  also the observation set that settles the open mechanics question
  below; note the first hour where the rolling and calendar models
  predict different results.

## Cap mechanics, verified 2026-12-19 from the run records

Established:

1. The cap is 200 NEW skills per 24 hours, account-wide, enforced at
   submission by the platform's enforceNewSkillRateLimit. The refusal
   reads: HTTP 400, "Rate limit: max 200 new skills per 24 hours.
   Please wait before publishing more." Seen twice on 2026-12-18:
   goplaces-verification-checker at 10:01 PM PT and
   mcp-extension-conformance-checker the same evening.
2. Submissions count against the cap, not verified-live publications.
   The wall bound when the counterpart run had 142 submitted with only
   78 verified live; the 200 was reached across all of the night's
   streams together (factory run 142, CoreWeave family 5, MCP SDK 2.4
   family 4, Wave 5 and the other lanes).
3. Version publishes of EXISTING skills do not trip this limit. The
   hourly rotation published verified new versions at 10:44 PM, 10:57 PM
   and 11:21 PM on 2026-12-18 and every hour through 8:21 AM on
   2026-12-19, more than 40 version publishes after the refusal, none
   refused.

Unverified:

4. Rolling 24-hour window versus calendar reset. No platform
   documentation states the window type, and no observation in our
   records discriminates: every 2026-12-18 to 19 observation fits both
   a rolling window and a Pacific calendar day. This directive phases
   against the rolling reading because it is the conservative one.
   Tonight's tranche log is how the question gets settled.

## Amendment 2026-12-19 (retry-after-effect guard; applies from Tranche 1 tonight)

Added the same day, under the rule Ricky flagged from OpenClaw
2026.12.16: a write that may have taken effect is never repeated
blind; before any retry or next-tranche repetition, the mechanism
reads the served state and establishes whether the effect already
landed. The trailing-24-hour count above is a cap control computed
from our own submission records; it does not establish the served
state of any individual slug, and a submission whose outcome is
unknown (overload, timeout, a lost response) is exactly the one our
records may be missing. Therefore, in addition to the count:

- Before submitting each slug in a tranche, read its served state
  (GET https://clawhub.ai/api/v1/skills/<slug>). If the skill already
  stands on the platform, do not submit it: record it in the tranche
  log as landed (with the served version), count it in the trailing
  submissions if its landing falls inside the window, and move to
  the next slug.
- If a submission's outcome is unknown, resolve it by that same
  served read before the slug is submitted again in any later
  tranche. A slug is never re-submitted on the strength of our own
  log alone.
- A served read that cannot be obtained settles nothing: hold the
  slug for the next tranche and record the hold. Do not submit
  blind.

## Standing rules while firing (unchanged)

Submitted is not live until readback confirms the version advanced.
Downloads and installs are never blended in any report. Nothing is
padded, duplicated, or renamed to evade the cap.

## Record

Approved by Ricky by tap in the N-001 side chat, 2026-12-19 at about
9:18 AM PT. Recorded on this board the same morning by the home seat
(Noetica) so the directive stands where Seat 2 reads its orders. Full
evidence record on the home seat:
~/workspace/clawhub-status-20261218/FACTORY-SPREAD-20261219.md
