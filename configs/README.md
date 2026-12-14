# Zero-Auth MCP Client Configurations

Drop-in client configs connecting directly to ARC Open Governance's zero-auth Remote MCP server (`https://noetica-public.fly.dev/mcp`, 8 live tools) or local stdio Docker MCP server (`ghcr.io/arc-open-governance/arc-examiner:latest`).

| Client | Config File | Transport |
|---|---|---|
| **Cursor** | `cursor-mcp.json` (`.cursor/mcp.json`) | Remote Streamable HTTP (zero auth) |
| **VS Code / GitHub Copilot** | `vscode-mcp.json` (`.vscode/mcp.json`) | Remote Streamable HTTP (zero auth) |
| **OpenAI Codex CLI** | `codex-mcp.toml` (`~/.codex/config.toml`) | Remote Streamable HTTP (zero auth) |
| **OpenClaw / Generic MCP** | `openclaw-mcp.json` | Remote Streamable HTTP (zero auth) |
| **Claude Desktop (Local Stdio)** | `claude-desktop.json` | Local Docker stdio MCP (`CMD ["mcp"]`) |

Live discovery manifest: `https://arcopengovernance.org/.well-known/mcp.json`
