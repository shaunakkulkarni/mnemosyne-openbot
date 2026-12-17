# Mnemosyne for OpenBot

Free, local, self-hosted memory for [OpenBot](https://github.com/openbot-hub/openbot) agents.

OpenBot's built-in memory apps are hosted services. [Mnemosyne](https://github.com/mnemosyne-oss/mnemosyne) is an MIT-licensed, SQLite-backed memory that runs on your own machine. Since v4.0.0 Mnemosyne ships an MCP server with native **Streamable HTTP** — the transport OpenBot's MCP client speaks — so OpenBot can use it as a custom MCP server with no bridge or glue code.

Tested with OpenBot 0.91.1 (Ubuntu 26.04) and Mnemosyne 4.0.0.

## Requirements

- Mnemosyne 4.0.0+ (Python 3.10+): `pip install "mnemosyne-memory[mcp]"`
- OpenBot with custom MCP servers (Marketplace → Apps → Add custom; 0.72+)
- Optional, for local embeddings: `pip install "mnemosyne-memory[mcp,embeddings]"`

## Setup

### 1. Start the Mnemosyne MCP server

```bash
mnemosyne mcp --transport streamable-http --host 127.0.0.1 --port 8791
```

The server listens on `http://127.0.0.1:8791/mcp` (loopback only; no token needed on loopback).

To keep it running, install the systemd user unit in `systemd/mnemosyne-mcp.service` (edit `ExecStart` if `mnemosyne` isn't in `~/.local/bin`):

```bash
mkdir -p ~/.config/systemd/user
cp systemd/mnemosyne-mcp.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now mnemosyne-mcp.service
```

### 2. Add it in OpenBot

1. Open **Marketplace → Apps → Add custom**
2. Name: `mnemosyne`
3. URL: `http://127.0.0.1:8791/mcp`
4. **Test connection**, then switch the server on

### 3. Point your agents at it

Append the block from [`agent-instructions.md`](agent-instructions.md) to each agent's `AGENTS.md`:

```markdown
## Memory
- Mnemosyne is the main memory: call `mnemosyne_recall` before answering anything that depends on past facts, preferences, or decisions.
- Save durable facts, preferences, and decisions with `mnemosyne_remember` (scope `global` for user-level facts, `session` for conversation-only context, with a fitting `source`).
- OpenBot's memory tools (`openbot.remember`, `openbot.search_memories`, `openbot.forget_memory`) and the local `memory` tool are fallback only, unless the user asks for them or Mnemosyne is unavailable.
- Standing always/never rules stay in AGENTS.md files, not in memory.
```

## Verify

- `systemctl --user status mnemosyne-mcp.service`
- In OpenBot, **Test connection** on the server shows the `mnemosyne_*` tools
- Ask an agent something that needs a past fact; it should call `mnemosyne_recall`

## Notes

- **Tools**: the native server exposes the full Mnemosyne toolset (~30 tools: remember, recall, stats, canonical facts, triples, export/import, etc.).
- **Data**: `~/.hermes/mnemosyne/data/mnemosyne.db` by default; set `MNEMOSYNE_DATA_DIR` to move it.
- **Scope**: `MNEMOSYNE_DEFAULT_SCOPE=global` makes memories written without an explicit scope visible to every agent (the systemd unit sets it). Without it, the MCP default is `global` too; `session` keeps them conversation-local.
- **Security**: binding a non-loopback host requires a bearer token (`MNEMOSYNE_MCP_TOKEN` or `MNEMOSYNE_MCP_TOKENS`); Streamable HTTP additionally requires `MNEMOSYNE_MCP_ALLOWED_HOSTS`. Keep it on loopback unless you've set those.

## Legacy: Mnemosyne 3.x

Mnemosyne 3.x's MCP server only spoke SSE, which OpenBot's client does not support. If you can't upgrade to 4.0.0, [`legacy/mnemosyne_mcp_http_bridge.py`](legacy/mnemosyne_mcp_http_bridge.py) re-exposes its three core tools (remember / recall / stats) over Streamable HTTP. It needs `mcp<2`, `starlette` and `uvicorn`, and is not needed on 4.0.0+.

## License

MIT
