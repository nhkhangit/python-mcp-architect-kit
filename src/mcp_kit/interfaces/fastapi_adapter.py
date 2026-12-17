"""Optional FastAPI HTTP/SSE adapter wrapping the transport-agnostic McpDispatcher."""

from __future__ import annotations

from typing import Any

from mcp_kit.application.registry import McpDispatcher


def create_app(dispatcher: McpDispatcher) -> Any:
    try:
        from fastapi import FastAPI
    except ImportError as exc:
        raise RuntimeError(
            "FastAPI is not installed. Run `pip install -r requirements.txt` to enable HTTP mode."
        ) from exc

    app = FastAPI(title="Geometal MCP Architect Kit", version="0.1.0")

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {"status": "ok", "tools_registered": len(dispatcher.registry.list_tools())}

    @app.post("/mcp")
    def handle_mcp(payload: dict[str, Any]) -> dict[str, Any]:
        return dispatcher.dispatch(payload)

    return app
