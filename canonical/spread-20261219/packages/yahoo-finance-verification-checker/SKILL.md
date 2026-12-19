---
name: yahoo-finance-verification-checker
description: Use when an agent has run Yahoo Finance (yahoo-finance by ajanraj) and its output is about to be trusted: verifies that quoted prices, fundamentals, earnings dates, dividends, and options figures came from the right symbol and the right yf subcommand, are current rather than stale or rate limited output, and match a fresh re-run. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside yahoo-finance; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: yahoo-finance
  subject-publisher: ajanraj
  subject-version: 1.0.0
---

# Yahoo Finance Verification Checker

Yahoo Finance, in this skill, is a Python CLI named `yf` built on the yfinance library, requiring Python 3.11+ and `uv`, with dependencies installed on first run through PEP 723 inline script metadata. Its subcommands cover `price`, `quote`, `fundamentals` (PE ratios, EPS, market cap, margins, analyst targets), `earnings`, `profile`, `dividends`, `ratings`, `options`, `history` over ranges from 1d to max, `compare`, and `search`, across US, Indian (`.NS` and `.BO`), crypto (`BTC-USD`), and forex (`EURUSD=X`) symbol formats. Market figures travel straight into decisions, and a right number for the wrong symbol, or a stale number presented as live, is worse than no number. This checker re-runs the same command on the same symbol before the figure counts.

## What the subject claims

- `yf AAPL` is shorthand for `yf price AAPL`, and `yf quote MSFT` gives the detailed quote.
- `yf fundamentals NVDA` shows "PE ratios, EPS, market cap, margins, ROE/ROA, analyst targets."
- `yf earnings TSLA` shows the next earnings date, EPS estimates, and earnings history with surprises.
- `yf options SPY` shows near the money calls and puts with strike, bid and ask, volume, open interest, and IV.
- Symbol formats are explicit: Indian NSE names carry `.NS`, BSE names `.BO`, crypto pairs look like `BTC-USD`, and forex pairs like `EURUSD=X`.
- The skill warns that Yahoo Finance may rate limit excessive requests, and that some data, such as options and dividends, "isn't available for all securities."

## Failure modes this checker watches

### Wrong symbol, confident figure
A bare ticker resolves to a different listing than intended, or a suffix is dropped so an Indian stock is read as a US name. The number is real, the company is wrong, and every downstream comparison inherits the error.

### Stale or cached figure presented as live
A price from an earlier run, a closed market, or a delayed feed is quoted as the current price. The skill's own rate limiting warning means a failed refresh can quietly leave yesterday's output standing in for today's.

### Subcommand mix-up
Figures from `fundamentals` are reported as if from `quote`, an analyst target is quoted as a price, or a dividend yield from `dividends` is paired with a price from a different day. Each subcommand answers a different question with a different as-of time.

### Empty data read as zero
A security with no options chain or no dividend returns little or nothing, and the gap is reported as zero volume, zero yield, or no earnings event rather than as unavailable. The skill states some data is not available for all securities, so absence is a finding, not a number.

### Comparison across mismatched inputs
`yf compare` output or a hand built table mixes symbols at different times, currencies, or ranges, so a side by side table implies a precision the inputs never had. Currency and market differences vanish in the formatting.

## Procedure

1. Record the exact `yf` command, subcommand, symbol string, and range for every figure in the output, plus the time the command ran. Refuse to verify figures whose command is unknown.
2. Confirm each symbol against `yf search` for the intended company or instrument, checking suffixes (`.NS`, `.BO`), pair formats (`BTC-USD`, `EURUSD=X`), and currency.
3. Re-run the identical command at check time and compare each reported figure field by field, noting the re-run time and whether the relevant market was open.
4. Check that each figure is attributed to the subcommand that produces it: prices to `price` or `quote`, valuation to `fundamentals`, dates and estimates to `earnings`, yield and ex-date to `dividends`, chain data to `options`.
5. Flag any field that came back empty, NaN, or missing in either run and was reported as zero or as a definite value.
6. For `history` figures, confirm the range argument (1d, 5d, 1mo, 1y, ytd, max and the rest) matches the period claimed in the report.
7. For `compare` tables, confirm all symbols were run together, and state each symbol's currency and exchange alongside its figures.
8. If a re-run fails with a rate limit or connection error, mark the figure unverified rather than passing it on the earlier output.

## Verdict form

`YAHOO-FINANCE-VERIFY: PASS` or `YAHOO-FINANCE-VERIFY: FAIL <mode> <evidence>`, with fields: commands and symbols checked, figures compared, re-run time and market state, empty fields reported as values, mismatches found.

## Worked example

An example run: an agent quotes a price and a PE ratio for an Indian bank from `yf price RELIANCE` and `yf fundamentals RELIANCE.NS`, mixing a bare symbol in one call with the NSE suffixed symbol in the other, and reports a dividend yield of zero when `yf dividends` returned no data. The checker confirms the intended listing with `yf search`, re-runs both calls on the suffixed symbol, and finds the price belongs to a different instrument and the yield is unavailable, not zero. Verdict: FAIL wrong-symbol, evidence naming both symbol strings and the empty dividend result.

## Limits

This checker verifies that figures match what yfinance returns for the stated symbol at check time; it cannot verify Yahoo's own data against exchange records, and prices move between runs, so small differences within a stated time window are noted, not failed. It cannot judge whether a metric supports an investment conclusion. Delayed data, corporate actions, and restatements on Yahoo's side are outside its reach.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "yahoo-finance-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
