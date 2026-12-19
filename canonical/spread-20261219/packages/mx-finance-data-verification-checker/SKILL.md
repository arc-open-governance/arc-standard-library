---
name: mx-finance-data-verification-checker
description: Use when an agent has run All-Market Financial Data Hub (mx-finance-data by financial-ai-analyst) and its output is about to be trusted: verifies that the entities and indicators in the returned xlsx and Markdown files match the original query, that entity counts and the 500-entity batch cap were honored, and that the two output files agree with each other. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside mx-finance-data; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: mx-finance-data
  subject-publisher: financial-ai-analyst
  subject-version: 1.0.12
---

# All-Market Financial Data Hub Verification Checker

All-Market Financial Data Hub (mx-finance-data) answers natural language financial questions from the Eastmoney database. The agent passes a question through `--query` and the extracted indicators through `--indicators` to `scripts/get_data.py`, and the skill returns two files, an `mx_finance_data_<query-id>.xlsx` workbook with one sheet per entity and indicator combination, and an `mx_finance_data_<query-id>.md` file said to carry the same tables. Financial figures get acted on, in research notes, reviews, and allocation decisions, so a wrong entity, a dropped indicator, or a stale value inside a tidy spreadsheet does real damage. This checker re-reads the run's own record before any number from it is trusted.

The checker works from the run's own artifacts: the command line, the printed summary, and the two output files.
Nothing here requires trusting the agent's narration of the run.
Where the artifacts and the narration disagree, the artifacts govern, and the disagreement itself is reported.

## What the subject claims

- Coverage spans A-shares, Hong Kong and US stocks, funds, bonds, sectors, indices, and issuers, with real-time quotes, quantitative data, and financial statement data.
- The run prints an entity count and a mode line: "识别实体数" (recognized entities), direct lookup at five or fewer entities, and batch lookup above five, processing at most the first 500 valid entities.
- `--indicators` must carry only indicators and time ranges drawn from the user's own wording, with no entity names repeated inside it.
- The two output files agree: the Markdown file is described as "与 Excel 内容一致" (identical in content to the Excel file), with one second-level heading per sheet.
- The only credential is the `EM_API_KEY` environment variable, and the document forbids hardcoding or exposing it in code, prompts, logs, or output files.

## Failure modes this checker watches

**Entity substitution or loss.** Entity recognition runs before lookup, and a name that resolves to the wrong listed company, or one of several named entities silently dropped, produces a clean table about the wrong subject. Every downstream figure is then accurate-looking and entirely misaddressed.

**Indicator drift.** The `--indicators` string is extracted by the calling agent, not by the database. If it rewrites the user's wording, adds an indicator never asked for, or drops the time range, the returned data answers a different question than the one posed, and the mismatch is invisible in the output files alone.

**Batch truncation presented as complete.** Above 500 recognized entities the skill processes only the first 500. A run that recognized 800 entities and returned 500 can be quoted as a full-market result unless the recognized count and the returned count are compared side by side.

**Excel and Markdown divergence.** The two files are presented as identical in content. If a sheet is missing from the Markdown, or a value differs between them, whichever file a reader happens to open becomes the record, and two readers can cite two different numbers from one run.

**Stale or mislabeled time range.** Real-time quotes, historical ranges like "近一年营收" (revenue over the past year), and statement periods look alike in a table. A run whose dates do not match the requested range, or whose quote timestamp is old, passes as current market data.

**Key leakage in outputs.** The document forbids exposing `EM_API_KEY` in logs or output files. A run transcript or generated file that contains the key turns a data query into a credential disclosure.

## Procedure

1. Recover the exact `--query` and `--indicators` strings used. Confirm the indicators string contains no entity names and preserves the user's own wording and time range.
2. Read the run's printed summary. Record the recognized entity count, the lookup mode, and the returned entity count, and confirm the mode matches the count (direct at five or fewer, batch above five).
3. List every entity named in the original question and tick each one against the sheets in the xlsx file. Refuse the output if any named entity is absent or replaced by a different company.
4. If the recognized count exceeds 500, confirm the output is labeled as a partial first-500 result before it is quoted anywhere. If it is presented as complete, fail the run.
5. Open both output files. Match each xlsx sheet to its Markdown heading and spot-check at least three values per sheet across the two files. Any mismatch fails the run.
6. Check the dates inside the tables against the requested range, and check the quote timestamp for real-time requests. A table outside the asked range fails.
7. Scan the run transcript and both output files for the `EM_API_KEY` value or any credential-shaped string. Any appearance fails the run.
8. Spot-check one headline figure (a price, a market cap, a revenue line) against an independent source for the same entity and date before the figure is cited.
9. Check units and currency on every figure quoted: yuan versus Hong Kong dollars versus US dollars, and shares versus tens of thousands of shares, are stated in the sheet or they are not quoted.
10. Confirm the two files carry the same query id in their names, so the pair being compared is one run and not two runs mixed together.
11. If the question used a pronoun or a supplied file of entity names, confirm the resolved entity list was shown and matches what the user intended before the data is used.
12. Record the run's printed row count and compare it with the rows actually present in the Markdown file; a gap means a sheet or table was dropped in conversion.

## Verdict form

`MX-FINANCE-DATA-VERIFY: PASS` or `MX-FINANCE-DATA-VERIFY: FAIL <mode> <evidence>`, with fields: query, indicators string, recognized entities, returned entities, sheets checked, files compared, figure spot-checked.

## Worked example

An example run asks for the dynamic price-to-earnings ratio of six named stocks.
The summary line reports 6 recognized entities in batch mode and 6 returned, which looks complete.
The checker lists the six names from the question against the workbook sheets.
It finds five correct sheets plus one sheet for a different company whose name shares characters with the sixth stock.
The verdict is FAIL entity-substitution, with the mismatched sheet name as evidence.
None of the figures are quoted until the query is rerun with the sixth entity stated unambiguously.

## Limits

This checker cannot verify that the Eastmoney database itself is accurate or current at the source.
It verifies that the run faithfully carried the question to the data and the data to the files.
It cannot detect an upstream data error that is consistent across both output files.
It does not judge whether a financial figure supports any investment conclusion.
Market data moves, so a PASS describes the run at the time it was checked, not the market an hour later.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "mx-finance-data-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
