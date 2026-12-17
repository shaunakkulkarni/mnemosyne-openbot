#!/usr/bin/env python3
"""Streamable-HTTP bridge for Mnemosyne 3.x MCP tools.

Mnemosyne 3.x's bundled MCP server only speaks SSE, which OpenBot's MCP
client does not support. This bridges the three core tools (remember /
recall / stats) to Streamable HTTP on loopback.

Not needed on Mnemosyne >= 4.0.0: its MCP server has native
`--transport streamable-http`. Requires `mcp<2`, `starlette`, `uvicorn`.
"""

import json
import os

from mcp.server import Server
from mcp.server.fastmcp.server import StreamableHTTPASGIApp
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.applications import Starlette
from starlette.routing import Route

from mnemosyne.mcp_tools import get_tool_definitions, handle_tool_call

ALLOWED = {"mnemosyne_recall", "mnemosyne_remember", "mnemosyne_stats"}

HOST = os.environ.get("MNEMOSYNE_MCP_HTTP_HOST", "127.0.0.1")
PORT = int(os.environ.get("MNEMOSYNE_MCP_HTTP_PORT", "8791"))

server = Server("mnemosyne")


@server.list_tools()
async def list_tools():
    from mcp.types import Tool

    return [Tool(**t) for t in get_tool_definitions() if t.get("name") in ALLOWED]


@server.call_tool()
async def call_tool(name: str, arguments: dict):
    from mcp.types import TextContent

    if name not in ALLOWED:
        return [TextContent(type="text", text=json.dumps({"status": "error", "message": f"tool not allowed: {name}"}))]
    try:
        result = handle_tool_call(name, arguments)
        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]
    except Exception as e:  # noqa: BLE001
        return [TextContent(type="text", text=json.dumps({"status": "error", "message": str(e)}, indent=2))]


manager = StreamableHTTPSessionManager(app=server, stateless=True)

app = Starlette(
    routes=[Route("/mcp", endpoint=StreamableHTTPASGIApp(manager))],
    lifespan=lambda _app: manager.run(),
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=HOST, port=PORT, log_level="info")
