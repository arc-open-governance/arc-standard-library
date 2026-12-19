---
name: n8n-verification-checker
description: Use when an agent has run n8n (n8n by thomasansems) and its output is about to be trusted: verifies that created workflows are complete functional node graphs rather than placeholder instructions, that validation and dry runs actually ran through n8n_tester.py, and that activation, execution, and performance claims match the n8n API record. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside n8n; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: n8n
  subject-publisher: thomasansems
  subject-version: 2.0.0
---

# n8n Verification Checker

The n8n skill manages workflow automations through three scripts: `scripts/n8n_api.py` for listing, creating, activating, and executing workflows, `scripts/n8n_tester.py` for structure validation, dry runs, and test suites, and `scripts/n8n_optimizer.py` for performance analysis and a 0 to 100 performance score. Its central creation rule is strict: workflows must be complete, with real nodes such as `n8n-nodes-base.httpRequest`, `n8n-nodes-base.code`, and `n8n-nodes-base.set`, properly connected, never placeholder instruction nodes. Because a workflow JSON can look convincing while doing nothing, and an activation claim can outrun the API record, this checker verifies the artifact and the API state independently.

## What the subject claims

- Creation rule: "Generate COMPLETE workflows with all functional nodes" and never create "'Setup Instructions' placeholder nodes" or workflows "with only TODO comments".
- Connection is verified by `python3 scripts/n8n_api.py list-workflows --pretty`, using `N8N_API_KEY` and `N8N_BASE_URL`, with keys kept out of plaintext shell config files.
- Validation covers structure (required fields, node names and types, connection targets exist), configuration (credentials configured, HTTP nodes have URLs, webhook nodes have paths), and flow (trigger node present, no circular dependencies).
- Testing is done with `n8n_tester.py dry-run --id <workflow-id> --data ...` or `--data-file`, and multi case runs with `test-suite`, before activation.
- The optimizer's performance score weights success rate at 50 percent, complexity at 30 percent, with bottleneck penalties (critical minus 20, high minus 10, medium minus 5) and plus 5 per implemented best practice, banded 90 to 100 excellent down to 0 to 49 poor.

## Failure modes this checker watches

**Placeholder workflow delivered as complete.** The created JSON contains a Code node whose content is instructions to add the real nodes later, or a chain of text only nodes with no HTTP Request node where an API call was promised. It passes a casual read and fails the subject's first rule, and anyone activating it gets an automation that silently does nothing.

**Validation claimed, never run.** The agent reports a workflow as validated without a `n8n_tester.py validate` result, or waves through its errors and warnings. Structural faults such as a connection target that does not exist, or an HTTP node with no URL, then surface only as failed production executions.

**Dry run with toy data only.** A single dry run with an empty or trivial payload passes, while realistic data hits an unconfigured credential, a missing required parameter, or a branch the test never reached. The subject's own guidance calls for multiple test cases and edge cases through `test-suite`.

**Activation state mismatch.** The agent reports a workflow live, but `list-workflows --active true` does not include it, or it was activated before testing despite the subject's inactive first deployment practice. The reverse also matters: a workflow reported deactivated after an incident that is still active keeps firing.

**Performance score quoted without its basis.** An optimizer score repeated without the underlying execution window (`--days`), success and failure counts, or the bottleneck penalties cannot be checked, and a score from a handful of executions reads as far more solid than it is. Scores also drift when quoted from an old `analyze` run after the workflow changed.

**Credential exposure in the working record.** The subject warns against persisting `N8N_API_KEY` in `~/.bashrc` or `~/.zshrc`. A run that exports the key into a shell rc file, a workflow JSON, or a shared log has traded a working automation for a leaked credential.

## Procedure

1. Fetch the workflow as the API sees it with `n8n_api.py get-workflow --id <workflow-id> --pretty`. Walk the node list: confirm real node types, a trigger node, and that every connection target exists. Flag any node whose code or text is setup instruction or TODO content.
2. Run `n8n_tester.py validate --id <workflow-id>` yourself and compare its errors and warnings against what the agent reported. Any unreported error fails the run.
3. Check the test evidence: at least one `dry-run` with realistic data, and for anything user facing, a `test-suite` result with its passed and total counts. Confirm the dry run status in the tester output rather than the agent's summary.
4. Verify state claims against the API: `list-workflows --active true` for activation claims, and `list-executions --id <workflow-id>` plus `get-execution` for any claim about a specific run's outcome.
5. For performance claims, rerun `n8n_optimizer.py analyze --id <workflow-id> --days <same window>` and compare the score, health status, and bottleneck list. Note the execution count behind the score in the verdict.
6. Scan the run's artifacts and shell history for the API key value or fragments of it, and check that no shell rc file was edited to persist it.

## Verdict form

`N8N-VERIFY: PASS` or `N8N-VERIFY: FAIL <mode> <evidence>` with fields: workflow id, node and connection count, placeholder nodes found, validation result, dry run or test suite result, active state confirmed, optimizer score and window if quoted.

## Worked example

In an example run, an agent delivers a workflow described as "Manual Trigger to HTTP Request to Code to Response" and reports it validated and activated. The checker fetches it with `get-workflow` and finds three nodes, the middle one a Code node containing only the comment "Add HTTP nodes here, configure APIs". The verdict is FAIL placeholder-workflow with the node content as evidence, and activation is reversed with `deactivate` until a complete workflow passes validation and a dry run.

## Limits

This checker cannot judge whether a workflow's business logic is the logic the user actually wanted, only that the graph is complete, valid, tested, and in the claimed state. It cannot verify credentials configured inside the n8n UI beyond the warnings the tester emits, and it cannot predict failures from upstream APIs that were healthy during the dry run window.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "n8n-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
