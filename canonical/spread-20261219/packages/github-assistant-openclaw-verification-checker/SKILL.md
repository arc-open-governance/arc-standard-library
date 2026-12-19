---
name: github-assistant-openclaw-verification-checker
description: Use when an agent has run OpenClaw GitHub Assistant (openclaw-github-assistant by conorkenn) and its output is about to be trusted: verifies repo lists, CI status, and activity against the account named by GITHUB_USERNAME, and confirms created issues and repositories exist with the content approved. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside openclaw-github-assistant; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: openclaw-github-assistant
  subject-publisher: conorkenn
  subject-version: 2.0.1
---

# OpenClaw GitHub Assistant Verification Checker

OpenClaw GitHub Assistant queries and manages GitHub through a personal access token configured as `GITHUB_TOKEN` and `GITHUB_USERNAME` (or `github.token` and `github.username` in `~/.openclaw/openclaw.json`). Its capability table lists `list_repos`, `get_repo`, `check_ci_status`, `create_issue`, `create_repo`, `search_repos`, and `get_recent_activity`. Its answers are conversational summaries of live account state, and its writes are real: an issue or a repository created through it exists the moment the call returns. The risks are the quiet ones: state read from the wrong account, a CI status that was already stale, an issue filed in the wrong repository. This checker re-reads GitHub state independently before the summary or the write is trusted.

## What the subject claims

- Seven named capabilities: `list_repos` (list your repositories with filters), `get_repo`, `check_ci_status` (CI/CD pipeline status), `create_issue`, `create_repo`, `search_repos`, and `get_recent_activity` (recent commits).
- Setup requires a classic personal access token with `repo` scope required and `read:user` optional, configured by environment variables or in `~/.openclaw/openclaw.json`, followed by `openclaw gateway restart`.
- Rate limits are stated plainly: "Unauthenticated requests: 60/hour" and "Authenticated requests: 5,000/hour".
- Security notes require minimal scopes (`repo` for private repos, `public_repo` for public-only), warn never to commit the token or share it publicly, and advise against storing tokens in shell profiles on shared machines.
- The usage examples show the conversational contract: "List my Python repos", "Check CI status on my main project", "Create an issue about the bug", each answered by performing the named capability.

## Failure modes this checker watches

**Wrong account's state.** The token and the username are separate configuration values. A token belonging to one account paired with another's username, or a token with access to organisation repositories, can return a repo list or activity feed that is real GitHub data but not the user's. Every summary inherits the error, and nothing in the output names the account it came from unless the checker asks.

**CI status reported past its moment.** `check_ci_status` reads a moving target. A run reported as passing may have been superseded by a newer run that failed, or the status shown may belong to a different branch or commit than the one the user asked about. A green light quoted minutes later, without its commit SHA and timestamp, drives merge and deploy decisions on stale evidence.

**Writes in the wrong repository.** `create_issue` and `create_repo` act on names resolved conversationally: "my main project" and "the bug". A near-named repository, a fork, or an organisation repo with a similar name can receive the issue, where it sits publicly visible and notifies strangers. The agent's confirmation ("issue created") is true and still wrong.

**Filtered lists read as complete lists.** `list_repos` with filters and `search_repos` return subsets. A summary that turns "your Python repos" into a claim about all your repos, or a search with no hits into "that repository does not exist", overstates what the call established, especially where pagination or the 60 per hour unauthenticated limit truncated the result.

**Activity misattributed.** `get_recent_activity` returns recent commits; summarised loosely, commits by collaborators, bots, or automation can be narrated as the user's own work, and commits on a fork or a different branch can be folded into the wrong project's story.

**Token exposure in the verification trail.** The setup puts a long-lived token in environment variables or a plaintext config file. Logs, transcripts, or a config file committed to a repository during the session can carry the token with them, and the subject's own notes name exactly this as the thing to prevent.

**Stale configuration after a token change.** Setup ends with `openclaw gateway restart` for a reason: a gateway still running with an old token or an old username serves yesterday's credentials with today's confidence. A run made after a config edit but before a restart can read a different account's state than the config file suggests, and the mismatch is invisible in the output.

**Existence claims beyond the token's reach.** A token sees only what its scopes and the account's access allow. A search that finds no private repository may mean the repository is absent, or that the token cannot see it. The subject states the unauthenticated limit of 60 per hour against 5,000 authenticated; a run silently operating unauthenticated or rate limited returns partial data that reads as complete.

## Procedure

1. Establish the account: confirm the configured `GITHUB_USERNAME` and, from an authenticated identity call or the account the token resolves to, that the token belongs to that same account. Record the account name in the verdict; any output that cannot be tied to it fails.
2. Check the configuration's hygiene without printing secrets: confirm whether credentials came from environment variables or `~/.openclaw/openclaw.json`, confirm the gateway was restarted after the last config change, and confirm no token value appears in the session's output, logs, or any file written during the run.
3. For a repo list or search result, re-run the same query and compare membership. Note the filters applied and whether the result was paginated or rate limited; a summary must carry the filter scope ("Python repos") and must not be restated as an unfiltered claim.
4. For CI status, re-read the status at check time and record the workflow run's commit SHA, branch, and timestamp alongside the conclusion. If a newer run exists for the same branch, the older status is stale and the verdict fails any claim built on it.
5. For a created issue, fetch it back from GitHub: confirm the repository (owner and name), the title, and the body match what the user approved, and that it was created by this run rather than being a pre-existing similar issue. Record its number and URL as evidence.
6. For a created repository, fetch it back: confirm owner, name, and visibility (public versus private) match what was approved. A visibility mismatch fails outright, since a repo intended private and created public is an exposure, not a typo.
7. For recent activity, verify a sample of the reported commits against the repository's actual commit list: SHA, author, branch, and timestamp must match, and the summary must not attribute another author's commits to the user.
8. Confirm scope discipline: the work done should be possible under the minimal scopes the subject prescribes; if the run relied on broader access than the task needed, note it as a finding even when the output is correct.
9. Confirm the run was authenticated as intended: where response metadata or rate limit information is available, check the run operated under the authenticated 5,000 per hour budget rather than the 60 per hour unauthenticated one, and that no call in the run failed with a rate limit error that was silently swallowed into a partial list.
10. Check negative claims with extra care: any "no such repository", "no failing runs", or "no recent activity" conclusion must be restated with its scope (account, filters, token visibility, and time window) before it counts, because each of those bounds can manufacture an empty result.
11. Verify the gateway state matched the config at run time: if credentials or username changed during the session, confirm a restart happened between the edit and the first call that relied on it.

## Verdict form

`OPENCLAW-GITHUB-ASSISTANT-VERIFY: PASS` or `OPENCLAW-GITHUB-ASSISTANT-VERIFY: FAIL <mode> <evidence>` with fields: account confirmed (username), reads re-run and matched (count), CI status (SHA, branch, checked-at time), writes fetched back (issues and repos, with numbers or URLs), token exposure found (yes or no).

## Worked example

An example run: a user asks to create an issue about a login bug in "my main project", and the agent reports the issue created. The checker fetches the issue back and finds it in an organisation repository with a similar name that the token can also reach, not in the user's own project repository, where the team will never see it and where the bug details are now visible to the whole organisation. Verdict: `OPENCLAW-GITHUB-ASSISTANT-VERIFY: FAIL wrong-repository-write issue #42 filed in org/repo, approved target was user/repo`.

## Limits

This checker verifies state at check time through the same API surface; it cannot recover an issue or repository state that was edited or deleted between the run and the check, only flag the discrepancy. It cannot judge whether an issue's content is a good bug report, only that it is the content approved, in the repository approved. Rate limits can delay re-reads, and a check run under a different token than the subject's may see a different slice of private state, which the checker reports rather than resolves.

Finally, this checker re-reads GitHub state through ordinary API reads
and creates nothing. Where proving a write would require a test issue or
a test repository, it reports the gap instead of writing. The evidence it
cites is the live object itself, its number, URL, and timestamps, so any
later reader can repeat the check against the same record.

Timestamps matter throughout: GitHub state is live, and a verdict is a
statement about the account as read at the check time recorded in it.
A PASS does not promise the next hour's CI run, only that the reported
one said what the summary claimed it said, on the commit it named.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "github-assistant-openclaw-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
