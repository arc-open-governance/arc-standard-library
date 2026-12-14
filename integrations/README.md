# ARC Machine Harness Integrations & Receipt Carriage

Drop-in, zero-dependency adapters for embedding ARC examination and verifiable `X-ARC-Receipt` carriage into open-source agent harnesses, CI pipelines, and machine-to-machine APIs.

## 1. GitHub Actions CI/CD Reflex + PR Carriage (`github-actions/arc-verify.yml`)

Copy `github-actions/arc-verify.yml` into `.github/workflows/arc-verify.yml`. On every PR, it runs deterministic examination, optionally settles an Ed25519 receipt (`attest: 'true'`), writes `$GITHUB_STEP_SUMMARY`, and (when `post-pr-comment: 'true'`) maintains one collapsible ARC Standing Badge comment on the PR using the default `GITHUB_TOKEN`.

## 2. Python Agent Hook (`python/arc_hook.py`)

Works with LangGraph, CrewAI, AutoGen, OpenAI Agents SDK, and FastAPI (zero external dependencies):

```python
from arc_hook import examine_and_settle

res = examine_and_settle(
    actor="my-org/my-agent",
    claim="Verified transfer schema and approval boundary before execution",
    framework="langgraph",
    repo="my-org/my-agent",
    attest=True,  # voluntary Ed25519 receipt + X-ARC-* carriage headers
)
headers = res["carriage_headers"]  # X-ARC-Receipt, X-ARC-Verify-URL, X-ARC-Badge-URL, X-ARC-Verdict
```

## 3. Node / Edge ESM Middleware (`node/arc-middleware.mjs`)

Works with Claude Agent SDK, OpenClaw, Express, Hono, and Cloudflare Workers (zero external dependencies):

```js
import { withArcExamination } from './arc-middleware.mjs';

const safeTool = withArcExamination(async (tx) => execute(tx), {
  actor: 'my-org/my-agent',
  framework: 'claude-agent-sdk',
  claim: (tx) => `Verified consequence boundary and rollback check for ${tx.id}`,
  attest: true,
});
```

## Standard Carriage Headers

| Header | Example |
|---|---|
| `X-ARC-Receipt` | `arcr-9f8e7d6c5b4a3210` |
| `X-ARC-Verdict` | `pass` |
| `X-ARC-Verify-URL` | `https://arcopengovernance.org/examine?receipt=arcr-9f8e7d6c5b4a3210` |
| `X-ARC-Badge-URL` | `https://noetica-public.fly.dev/v1/badge/my-org%2Fmy-agent.svg` |
