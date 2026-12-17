"""Unit tests for the Modular DDD MCP registry and JSON-RPC dispatcher."""

from __future__ import annotations

import json
import unittest

from mcp_kit.application.registry import McpDispatcher, ToolRegistry
from mcp_kit.domain.tool_contract import ToolDefinition, ToolValidationError
from mcp_kit.infrastructure.builtin_tools import register_builtin_tools


class TestMcpDispatcher(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = register_builtin_tools(ToolRegistry())
        self.dispatcher = McpDispatcher(self.registry)

    def test_initialize_and_tools_list(self) -> None:
        init_res = self.dispatcher.dispatch({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_res["result"]["serverInfo"]["name"], "geometal-mcp-kit")

        list_res = self.dispatcher.dispatch({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in list_res["result"]["tools"]]
        self.assertEqual(
            names,
            ["estimate_vps_ram", "summarize_bounded_context", "validate_adr_slug"],
        )

    def test_tools_call_estimate_vps_ram(self) -> None:
        res = self.dispatcher.dispatch(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "estimate_vps_ram",
                    "arguments": {"rust_instances": 1, "python_workers": 1, "postgres_mb": 220},
                },
            }
        )
        self.assertFalse(res["result"]["isError"])
        body = json.loads(res["result"]["content"][0]["text"])
        self.assertTrue(body["fits_1gb_vps"])
        self.assertEqual(body["total_estimated_mb"], 423)

    def test_tools_call_validation_error_returns_is_error_true(self) -> None:
        res = self.dispatcher.dispatch(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "validate_adr_slug", "arguments": {"filename": ""}},
            }
        )
        self.assertTrue(res["result"]["isError"])

    def test_unknown_tool_and_duplicate_registration(self) -> None:
        res = self.dispatcher.dispatch(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {"name": "nonexistent_tool", "arguments": {}},
            }
        )
        self.assertIn("error", res)
        self.assertEqual(res["error"]["code"], -32602)

        with self.assertRaises(ToolValidationError):
            self.registry.register(
                ToolDefinition(
                    name="estimate_vps_ram",
                    description="dup",
                    input_schema={},
                    handler=lambda _: {},
                )
            )


if __name__ == "__main__":
    unittest.main()
