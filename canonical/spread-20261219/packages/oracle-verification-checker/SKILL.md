---
name: oracle-verification-checker
description: Use when an agent has run Oracle (oracle by steipete) and its output is about to be trusted: verifies the advice against the actual codebase and tests, checks the bundle that was sent contained the right files and no secrets, and confirms session and engine details match what was reported. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside oracle; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: oracle
  subject-publisher: steipete
  subject-version: 1.0.1
---

# Oracle Verification Checker

Oracle, the `@steipete/oracle` CLI, bundles a prompt plus a selected file set into a one-shot request to a second model, by browser (the documented main path, GPT-5.2 Pro in ChatGPT) or by API, for debugging help, refactor plans, design checks, and cross-validation. Its own document states the stance plainly: "Treat outputs as advisory: verify against the codebase + tests." A second model's answer arrives fluent and confident whether it read the right files or not, and whether its claims about the code are true or invented. This checker performs the verification the subject itself prescribes, against the repository and the bundle record, before the advice is acted on.

## What the subject claims

- The golden path: "Pick a tight file set", preview with `--dry-run` plus `--files-report`, run in browser mode for the GPT-5.2 Pro workflow, and "if the run detaches/timeouts: reattach to the stored session (don't re-run)".
- Sessions are stored under `~/.oracle/sessions`, listed with `oracle status --hours 72` and reattached with `oracle session <id> --render`; a duplicate prompt guard exists and `--force` is only for a genuinely fresh run.
- File selection has sharp defaults: `node_modules`, `dist`, `coverage`, `.git`, and other named dirs are default-ignored, `.gitignore` is honored, symlinks are not followed, dotfiles are filtered unless explicitly patterned, and files over 1 MB are rejected.
- Budget guidance: "keep total input under ~196k tokens", using `--files-report` or `--dry-run json` to spot token hogs before spending.
- Engine rules: auto-pick uses `api` when `OPENAI_API_KEY` is set and `browser` otherwise, the browser engine supports GPT and Gemini only, and "API runs require explicit user consent" because they incur cost.
- Safety: "Don't attach secrets by default (`.env`, key files, auth tokens). Redact aggressively."

## Failure modes this checker watches

**Advice about files the model never saw.** If the bundle's globs quietly excluded the file that contains the truth (a default-ignored directory, a dotfile, a file over the 1 MB cap, a symlink target), the second model reasons about an incomplete codebase and still answers in full sentences. Acting on that advice means refactoring against a picture of the code that was never complete.

**Hallucinated code facts.** A second model with zero project knowledge can cite functions, file paths, and behaviors that do not exist, or describe the attached code incorrectly. Without a check against the repository, an invented API or a misread call site becomes the basis for a patch.

**Secrets in the bundle.** A broad `--file "src/**"` sweep or an explicit literal path can carry a `.env`, a key file, or embedded credentials into a request that leaves the machine, in browser mode into a ChatGPT session. The exposure happens at send time and cannot be recalled; prevention and post-run audit are the only controls.

**Duplicate spend and lost sessions.** A timed-out browser run that is re-run instead of reattached pays twice and can return two different answers to the same question, inviting cherry-picking. Sessions live in `~/.oracle/sessions`; a report that cannot name its session ID cannot be re-read or audited later.

**Consent and engine drift.** An API run started without the explicit user consent the document requires spends real money on the user's key. An engine or model different from the one reported (an API fallback when a browser run was claimed, a smaller model than GPT-5.2 Pro) changes how much weight the answer deserves.

**Stale context presented as current.** Oracle runs are one-shot and the model remembers nothing between runs. Advice from an earlier session, generated against an older tree, quoted after the code moved, is stale counsel wearing a fresh date.

**Prompt framing that pre-decided the answer.** Oracle starts with zero project knowledge, so the prompt is the model's whole world. A prompt that states a wrong premise (a misdescribed error, a constraint that does not exist) yields advice that is internally sound and externally useless, and the fluency of the answer hides the bad premise. The checker reads the prompt as part of the output, not just the reply.

**Selective quotation of a long answer.** A GPT-5.2 Pro browser run can return a long, hedged analysis. An agent that quotes only the confident recommendation and drops the model's stated caveats and alternatives has changed the advice in transmission. The summary must survive comparison with the full rendered session.

## Procedure

1. Identify the run: get its session ID from `oracle status --hours 72` (widening the window if needed) and reattach with `oracle session <id> --render`. A reported answer with no matching session fails provenance.
2. Reconstruct the bundle: from the session record and any `--files-report` or `--dry-run` output, list the files actually sent. Confirm the files the question depends on are in that list, and note exclusions caused by default-ignored dirs, `.gitignore`, the 1 MB cap, dotfile filtering, or unfollowed symlinks.
3. Audit the bundle for secrets: scan the sent file list and, where content is available, the bundle itself for `.env` files, key material, tokens, and credential patterns. Any secret sent fails the run and must be reported as an exposure, with rotation advised.
4. Check the budget and engine facts: token total against the ~196k guidance, engine actually used (browser or api), model actually used, and, for API runs, evidence of the user's explicit consent before the run.
5. Verify the advice against the codebase: for every concrete claim in the answer (a function exists, a file contains X, a call site behaves Y), check it in the repository directly. Claims that cannot be confirmed are marked unverified and must not be acted on as fact.
6. Verify any proposed patch or plan against the tests: where the advice recommends a change, run or identify the relevant existing tests and confirm the recommendation does not contradict their current behavior. Advice that requires changing a passing test needs that called out explicitly.
7. Check for duplicate runs: search the session list for the same prompt; if a re-run happened after a timeout instead of a reattach, note both sessions and treat divergent answers as unresolved, not as a choice.
8. Check freshness: confirm the bundle was built from the current working tree (no large uncommitted divergence between what was sent and what is on disk now) before treating the advice as applicable to the present code.
9. Read the prompt that was sent: check its factual premises (error text quoted verbatim, repro steps accurate, constraints real) against the repository and the session's own history. A premise contradicted by the record downgrades the whole answer to unverified, however good it sounds.
10. Compare the agent's summary of the answer against the full rendered session text: caveats, alternatives, and confidence language the model stated must survive into the summary. A recommendation quoted without a caveat the model attached to it fails fidelity.
11. Confirm slug and session hygiene: the run used a readable `--slug` or is otherwise identifiable, and no second run with the same prompt was started while the first was still in flight in browser mode.

## Verdict form

`ORACLE-VERIFY: PASS` or `ORACLE-VERIFY: FAIL <mode> <evidence>` with fields: session ID, engine and model confirmed, bundle files (count, key files present or missing), secrets found (count), token total, advice claims checked against the repo (n of m confirmed), duplicate sessions found (count).

## Worked example

An example run: an agent asks Oracle to review a refactor and reports the answer recommends replacing a hand-rolled cache in `src/cache.ts`. The checker lists the bundle from the session and finds `src/cache.ts` was never sent, because a glob exclusion for test files pattern-matched it, so the model described a cache it had not read and its recommendation targets functions that do not exist in the real file. Verdict: `ORACLE-VERIFY: FAIL bundle-missing-truth src/cache.ts absent from bundle file list; 3 of 5 code claims unconfirmed against repo`. The advice is set aside and the run repeated with the file explicitly attached.

## Limits

This checker can verify claims that are checkable in the repository; judgment calls in the advice (which design is better, which tradeoff to take) remain judgment calls, and the checker only marks their factual premises. If the bundle content itself was not retained, the secret audit works from the file list and may miss a credential embedded inside an innocuous looking file. It cannot verify what a browser session displayed beyond the stored session record, and it cannot recover a session that was never stored.

Finally, this checker treats the stored session as the evidence of record.
It does not start new Oracle runs to check old ones, because a fresh run
is a fresh opinion with fresh cost, not evidence about the earlier one.
Where the session record is incomplete, the checker says what is missing
and grades the advice unverified rather than filling the gap by rerun.

The verdict names the session it graded, because that session is the
only place the advice actually lives. A summary circulating without
its session ID is unverifiable by construction, and this checker
treats it as such however plausible its contents appear.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "oracle-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
