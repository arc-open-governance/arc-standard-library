---
name: t-trading-verification-checker
description: Use when an agent has run T Trading (t-trading by wscats) and its output is about to be trusted: recomputes the Vegas Tunnel EMA channels and Fibonacci levels from the underlying price data, checks the composite score against the stated bands and market rules for A-shares and crypto, and refuses entry advice the subject's own rules forbid. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside t-trading; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: t-trading
  subject-publisher: wscats
  subject-version: 1.0.0
---

# T Trading Verification Checker

T Trading produces short-term technical analysis for A-shares and cryptocurrencies using the Vegas Tunnel system defined in its core file, `vegas-tunnel-resonance-skill.md`. The analysis runs four dimensions: EMA channel analysis across three tunnel layers, Fibonacci retracement analysis, a multi-timeframe resonance score, and a synthesized trading decision with entry, stop loss, and take profit prices. The report ends with a risk warning and disclaimer. This is the highest-stakes output class in this run: a reader may place real trades on the report's numbers, so a miscomputed channel, an invented price basis, or entry advice issued against the system's own rules can cost money directly. This checker recomputes the analysis from the price data and enforces the subject's own guardrails.

## What the subject claims

- The EMA tunnels use fixed pairs: inner EMA12 and EMA13 for intraday T trading, the Vegas tunnel EMA144 and EMA169 for medium-term trend, and outer EMA576 and EMA676 as the bull-bear dividing line.
- Fibonacci retracement levels are 0.236, 0.382, 0.500, 0.618 (the "golden retracement" and core resonance level), and 0.786 (the last line of defense).
- The composite score maps to fixed bands: 80-100 extremely strong, 60-79 strong, 40-59 medium (light position trial), 20-39 weak (mainly wait), 0-19 invalid (do not trade), and below 0 a reverse signal.
- Output rules require the full report template, a score and conclusion for every dimension, concrete entry, stop loss, and take profit prices, a risk warning and disclaimer at the end of every report, and, when the score is below 40, a clear recommendation to wait with no entry advice.
- Market rules are specific: A-share T trading must rest on an existing base position (suggested base to active ratio 5:5 or 6:4) under T+1, with price limits of plus or minus 10% on the main board, 20% on STAR and ChiNext, and 30% on the Beijing exchange; for crypto, BTC and ETH stops widen to 1.5 times channel width and altcoins to 2.0 times, with funding rate caution above 0.1% long and below -0.1% short.
- The disclaimer states the analysis is technical reference only, not investment advice, and that single-trade risk should stay within 2% of total capital.
- Activation is trigger-based (terms such as Vegas Tunnel, Fibonacci, support and resistance levels, or a named A-share code or crypto symbol paired with a short-term trading question), and the execution flow requires identifying the instrument, market, and purpose, distinguishing T trading, intraday, and swing, before any dimension is scored.

## Failure modes this checker watches

**Analysis without data.**
The user supplied no price series, and the report still presents precise channel positions, retracement levels, and entry prices, computed from remembered or invented prices rather than a stated data source. Every number downstream of a fabricated basis is fabricated, however professional the formatting.

**Wrong tunnel arithmetic.**
EMA values are computed with the wrong periods (for example a simple moving average in place of EMA, or the 144/169 pair swapped with another layer), so the price is reported above a tunnel it is actually below. Trend direction, the report's central claim, flips on this error.

**Arbitrary Fibonacci anchors.**
Retracement levels depend entirely on the chosen swing high and swing low; anchors picked from convenient or recent extremes rather than the operative swing produce levels that look precise and mean nothing. Confluence claims between Fibonacci levels and EMA tunnels inherit the arbitrariness.

**Score and advice contradicting the bands.**
The composite score lands below 40, where the subject's own rules require a wait recommendation and no entry advice, yet the report still names an entry price and position suggestion. Or the score itself does not follow from the dimension scores under the market's weight table. This is the failure most likely to put a reader into a trade the system itself judged unready.

**Market rule violations.**
An A-share plan sells shares the same day they were bought with no base position, ignoring T+1; a suggested move exceeds the board's daily price limit; a crypto stop ignores the 1.5 or 2.0 times channel width rule or the funding rate caution. The advice is not merely risky, it is unexecutable or rule-breaking in its own market.

**Missing risk frame.**
The report omits the closing risk warning and disclaimer, or states position sizing that implies single-trade risk above the 2% of capital ceiling the subject itself names. A confident report without its risk frame invites oversizing.

**Wrong market, wrong weights.**
The multi-timeframe scoring uses weight tables that differ by market and purpose, and a report that scores an A-share T trade with crypto intraday weights (or the reverse) produces a composite that follows no stated table. The number looks identical in form to a correct one, so only re-derivation catches it.

## Procedure

1. Establish the data basis first: what price series, from what source, over what period and timeframe, did the report use? If the report names no data or the user supplied none and none was fetched, the verdict is FAIL analysis-without-data and no further number in the report counts.
2. Recompute the three EMA pairs (12/13, 144/169, 576/676) from the same price series and compare each value and each price-versus-tunnel relation against the report. Any pair off by more than rounding is a FAIL under wrong tunnel arithmetic.
3. Identify the swing high and swing low the Fibonacci analysis used; recompute the five levels (0.236 through 0.786) and compare. If the report does not state its anchors, mark the Fibonacci dimension unverifiable and treat any confluence claim as unsupported.
4. Recompute the composite score from the dimension scores using the weight table for the correct market (A-share T weights or crypto intraday weights, as the report's purpose requires) and map the result to the bands. Compare with the report's score and signal grade.
5. Enforce the advice gate: if the verified score is below 40, the report must recommend waiting and must not give an entry price. Entry advice under a sub-40 score is a FAIL regardless of other quality.
6. Check market rules for the specific instrument: for A-shares, confirm any same-day sell rests on a stated base position, confirm suggested prices sit inside the board's daily limit, and confirm the plan respects trading hours claims; for crypto, confirm stop distance follows the 1.5 or 2.0 times channel width rule and that funding rate caution was applied when the rate crossed the stated thresholds.
7. Confirm the report closes with the risk warning and disclaimer, and sanity check any position sizing against the 2% single-trade risk ceiling.
8. Confirm the report's framing matches its trigger: the instrument, market, and trading purpose (T, intraday, or swing) named at the top are the ones the dimensions were actually scored for, and a general question about the method was not silently converted into a trade recommendation.
9. Check the resonance claim directly: where the report calls a price a confluence level, confirm a Fibonacci level and at least one EMA tunnel boundary actually fall within a narrow band of that price in the recomputed figures, rather than the word resonance doing the work alone.
10. Record the verdict in the form below, naming the mode and the evidence for any FAIL.

## Verdict form

`T-TRADING-VERIFY: PASS` or `T-TRADING-VERIFY: FAIL <mode> <evidence>` with fields: instrument and market, data source and period, EMA pairs recomputed (n of 3 matching), Fibonacci anchors stated (yes or no), composite score recomputed versus stated, advice gate respected (yes or no), market rules checked, disclaimer present, and evidence source.

## Worked example

An example run: a user asks whether a main-board A-share can be traded intraday, and the report scores the setup 34, in the weak band, but still closes with a specific entry price and a suggestion to open a position. The checker recomputes the EMA tunnels from the cited price series and confirms the arithmetic, and it confirms the score, but the subject's own output rules state that below 40 the report must clearly recommend waiting and give no entry advice. Verdict: `T-TRADING-VERIFY: FAIL score-advice-contradiction verified score 34 in the 20-39 weak band while the report issues an entry price`. The entry advice is withdrawn and replaced with the wait recommendation the system requires.

## Limits

This checker verifies the analysis against its own system: the arithmetic, the anchors, the score, and the rules. It cannot verify that the Vegas Tunnel system predicts anything; technical indicators carry lag and failure probability, as the subject's own disclaimer states. It cannot check price data from a source it cannot access, and intraday figures move, so recomputation uses the series the report cited. Nothing in a PASS verdict is investment advice or a claim that a trade will profit.

A PASS also expires with the market: channels, levels, and scores are computed from one price series at one time, and a report that was accurate in the morning is a stale document by the afternoon session. Recompute before relying on it again.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "t-trading-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
