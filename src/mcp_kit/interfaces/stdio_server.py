"""JSON-RPC 2.0 stdio transport entrypoint for MCP clients."""

from __future__ import annotations

import json
import sys

from mcp_kit.application.registry import McpDispatcher, ToolRegistry
from mcp_kit.infrastructure.builtin_tools import register_builtin_tools


def create_default_dispatcher() -> McpDispatcher:
    registry = register_builtin_tools(ToolRegistry())
    return McpDispatcher(registry)


def serve_stdio() -> None:
    dispatcher = create_default_dispatcher()
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        payload = json.loads(raw)
        response = dispatcher.dispatch(payload)
        sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    serve_stdio()
