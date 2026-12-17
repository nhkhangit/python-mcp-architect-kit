"""Application-layer registry and JSON-RPC 2.0 dispatcher for MCP tools."""

from __future__ import annotations

import json
from typing import Any

from mcp_kit.domain.tool_contract import (
    ToolDefinition,
    ToolInvocation,
    ToolResult,
    ToolValidationError,
)


class ToolRegistry:
    """In-memory bounded-context registry for MCP tool definitions."""

    def __init__(self) -> None:
        self._tools: dict[str, ToolDefinition] = {}

    def register(self, tool: ToolDefinition) -> None:
        if not tool.name or " " in tool.name:
            raise ToolValidationError(f"Invalid tool name: {tool.name!r}")
        if tool.name in self._tools:
            raise ToolValidationError(f"Duplicate tool registration: {tool.name}")
        self._tools[tool.name] = tool

    def list_tools(self) -> list[dict[str, Any]]:
        return [self._tools[k].to_mcp_schema() for k in sorted(self._tools)]

    def get(self, name: str) -> ToolDefinition | None:
        return self._tools.get(name)


class McpDispatcher:
    """Handles JSON-RPC 2.0 MCP requests independently of transport (stdio/HTTP)."""

    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry

    def dispatch(self, payload: dict[str, Any]) -> dict[str, Any]:
        req_id = payload.get("id")
        method = payload.get("method")
        params = payload.get("params") or {}

        if method == "initialize":
            return self._ok(
                req_id,
                {
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {"name": "geometal-mcp-kit", "version": "0.1.0"},
                    "capabilities": {"tools": {}},
                },
            )

        if method == "tools/list":
            return self._ok(req_id, {"tools": self.registry.list_tools()})

        if method == "tools/call":
            return self._handle_call(req_id, params)

        return self._err(req_id, -32601, f"Method not found: {method}")

    def _handle_call(self, req_id: Any, params: dict[str, Any]) -> dict[str, Any]:
        name = params.get("name")
        arguments = params.get("arguments") or {}
        if not isinstance(name, str) or not isinstance(arguments, dict):
            return self._err(req_id, -32602, "Invalid params for tools/call")

        tool = self.registry.get(name)
        if tool is None:
            return self._err(req_id, -32602, f"Unknown tool: {name}")

        invocation = ToolInvocation(name=name, arguments=arguments)
        try:
            output = tool.handler(invocation.arguments)
            result = ToolResult(
                content=[{"type": "text", "text": json.dumps(output, ensure_ascii=False)}],
                is_error=False,
            )
        except ToolValidationError as exc:
            result = ToolResult(
                content=[{"type": "text", "text": str(exc)}],
                is_error=True,
            )
        return self._ok(req_id, result.to_dict())

    @staticmethod
    def _ok(req_id: Any, result: dict[str, Any]) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    @staticmethod
    def _err(req_id: Any, code: int, message: str) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}
