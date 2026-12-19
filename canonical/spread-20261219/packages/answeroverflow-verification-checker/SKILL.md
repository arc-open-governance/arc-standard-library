---
name: answeroverflow-verification-checker
description: Use when an agent has run Answer Overflow (answeroverflow by rhyssullivan) and its output is about to be trusted: verifies that a cited solution actually appears in the indexed Discord thread it is attributed to, that the thread, server, and channel context are reported correctly, and that the answer reflects the thread's resolution rather than an early guess inside it. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside answeroverflow; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: answeroverflow
  subject-publisher: rhyssullivan
  subject-version: 1.0.2
---

# Answer Overflow Verification Checker

Answer Overflow searches indexed public Discord support channels for solutions that exist only in community conversations. The skill's routes are a `site:answeroverflow.com` web search to surface threads, fetching a thread in Markdown through the `/m/<message-id>` URL (or the `.md` suffix, or an `Accept: text/markdown` request), and the MCP server at `https://www.answeroverflow.com/mcp` with tools such as `search_answeroverflow`, `search_servers`, `get_thread_messages`, and `find_similar_threads`. Discord threads are informal, meandering, and full of confident wrong turns on the way to an answer. An agent that lifts the first plausible message as the solution ships someone else's guess as established fact. This checker reads the whole thread before the citation counts.

The checker reads threads the way the subject's own tips demand: in full, in context, and to the end.
A thread is a conversation with a conclusion, not a bag of quotable lines.
The unit of verification is the thread's resolution, and every citation is measured against it.

## What the subject claims

- Answer Overflow "indexes public Discord support channels" and makes them searchable through Google and direct API access.
- Thread content is fetchable in Markdown by adding the `/m/` prefix or the `.md` suffix to a thread URL, or by sending `Accept: text/markdown`.
- URL patterns are fixed: threads at `/m/<message-id>`, servers at `/c/<server-slug>`, and channels at `/c/<server-slug>/<channel-slug>`.
- The MCP server offers `search_answeroverflow` with server and channel filters, `search_servers` for discovering indexed servers, `get_thread_messages` for a full thread, and `find_similar_threads`.
- The document itself warns that results are real Discord conversations, context may be informal, and threads often have back-and-forth discussion before the solution.

## Failure modes this checker watches

**Early guess cited as the resolution.** Threads commonly open with speculation, wrong fixes, and confident misdiagnosis before the working answer arrives, sometimes corrected by the original poster near the end. Quoting an early message as the solution inverts the thread's actual conclusion.

**Context stripped from the answer.** A fix that worked for one library version, one framework setup, or one server's specific configuration reads as universal once the surrounding messages are dropped. The document's own tip, to check the server and channel name for context, exists because official support and casual community channels carry different weight.

**Thread identity mismatch.** A citation whose message ID, server, or channel does not match the URL actually fetched sends the reader to a different conversation, or nowhere. Search snippets can also describe a thread the agent never opened.

**Snippet treated as the thread.** A `site:` search result snippet is a fragment chosen by a search index, not the discussion. Basing a solution on the snippet alone skips retractions, follow-up corrections, and the "edit: this did not work, use this instead" messages that decide what the thread really concluded.

**Stale solution for a moved target.** Library issues are version-sensitive. A thread from an older major version can be internally accurate and still wrong for the version in the user's project, and nothing in a short quote shows the date or version pins.

## Procedure

1. Record the search query used and the exact thread URL or MCP call behind every cited answer. A citation with no fetch behind it fails at this step.
2. Fetch the full thread in Markdown through the `/m/<message-id>` form and read it end to end, not only the cited message.
3. Locate the cited claim inside the thread. Confirm it appears, and then read what follows it: later corrections, retractions, or a different accepted fix supersede it, and any of those fails the citation as presented.
4. Identify who posted the working answer and whether the original poster or another participant confirmed it worked. An unconfirmed suggestion must be reported as unconfirmed.
5. Record the server and channel from the URL pattern and state whether the thread is an official support channel or a general community one, alongside the answer.
6. Extract the version, platform, or configuration conditions named in the thread and compare them against the user's situation. A mismatch must be flagged in the answer, not left implicit.
7. Check the thread's date against the current state of the library or tool. For fast-moving projects, look for a newer thread on the same error before relying on an old one.
8. If the MCP route was used, confirm the tool named in the report is the tool that fits the claim: a server-filtered claim needs `search_answeroverflow` with that filter, and a full-thread claim needs `get_thread_messages`, not a search snippet.
9. Confirm any code quoted from the thread is copied exactly, including version-specific flags and configuration keys, since a paraphrased snippet can change the one line that made the fix work.
10. Note whether similar threads found through `find_similar_threads` contradict the cited one; a live contradiction must be surfaced with the answer, not left in the index.

## Verdict form

`ANSWEROVERFLOW-VERIFY: PASS` or `ANSWEROVERFLOW-VERIFY: FAIL <mode> <evidence>`, with fields: query, thread URL, server and channel, cited message located, later correction present, confirmation in thread, version conditions.

## Worked example

An example run searches for a Prisma connection pooling fix and reports a configuration change quoted from the second message of a thread.
The checker fetches the full thread in Markdown and reads it to the end.
Near the end, the same poster writes that the change did not help.
A different setting, raising the pool timeout, is what resolved it, and the original poster confirms that in thread.
The verdict is FAIL early-guess-cited, with the later messages as evidence.
The answer is rewritten around the confirmed fix, with its source thread named.

## Limits

This checker verifies a citation against the indexed thread.
It cannot verify that the confirmed fix will work in the user's codebase, only that the thread actually concluded what was claimed.
Answer Overflow indexes public channels only, so absence of a thread is not evidence a problem has no Discord discussion.
Indexed content can lag or omit messages, and the checker can only read what the index serves.
It also cannot weigh a Discord consensus against official documentation; where the two conflict, the conflict is reported, not resolved by this checker.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "answeroverflow-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
