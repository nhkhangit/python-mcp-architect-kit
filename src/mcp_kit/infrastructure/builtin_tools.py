"""Zero-secret built-in Solution Architect MCP tools."""

from __future__ import annotations

import re
from typing import Any

from mcp_kit.application.registry import ToolRegistry
from mcp_kit.domain.tool_contract import ToolDefinition, ToolValidationError


def estimate_vps_ram(args: dict[str, Any]) -> dict[str, Any]:
    """Estimate steady-state RAM footprint for a polyglot Rust + Python stack."""
    rust_instances = int(args.get("rust_instances", 1))
    python_workers = int(args.get("python_workers", 1))
    postgres_mb = int(args.get("postgres_mb", 220))

    if rust_instances < 0 or python_workers < 0 or postgres_mb < 64:
        raise ToolValidationError("Invalid resource counts for RAM estimation")

    rust_mb = rust_instances * 28
    python_mb = python_workers * 140
    nginx_mb = 35
    total_mb = rust_mb + python_mb + postgres_mb + nginx_mb
    return {
        "rust_mb": rust_mb,
        "python_mb": python_mb,
        "postgres_mb": postgres_mb,
        "nginx_mb": nginx_mb,
        "total_estimated_mb": total_mb,
        "fits_1gb_vps": total_mb <= 850,
    }


def validate_adr_slug(args: dict[str, Any]) -> dict[str, Any]:
    """Validate whether an ADR filename follows NNNN-kebab-case.md convention."""
    filename = str(args.get("filename", "")).strip()
    if not filename:
        raise ToolValidationError("filename is required")
    valid = bool(re.fullmatch(r"\d{4}-[a-z0-9]+(?:-[a-z0-9]+)*\.md", filename))
    return {"filename": filename, "valid": valid}


def summarize_bounded_context(args: dict[str, Any]) -> dict[str, Any]:
    """Generate a standard 4-layer Modular DDD layout checklist for a bounded context."""
    context_name = str(args.get("context_name", "")).strip().lower()
    if not context_name or not re.fullmatch(r"[a-z0-9_-]+", context_name):
        raise ToolValidationError("context_name must be alphanumeric/snake/kebab")
    return {
        "bounded_context": context_name,
        "layers": ["domain", "application", "infrastructure", "interfaces"],
        "rule": "No direct imports across another module's domain or infrastructure layers.",
    }


def register_builtin_tools(registry: ToolRegistry) -> ToolRegistry:
    registry.register(
        ToolDefinition(
            name="estimate_vps_ram",
            description="Estimate RAM footprint for a polyglot Rust Axum + Python FastAPI VPS stack.",
            input_schema={
                "type": "object",
                "properties": {
                    "rust_instances": {"type": "integer", "default": 1},
                    "python_workers": {"type": "integer", "default": 1},
                    "postgres_mb": {"type": "integer", "default": 220},
                },
            },
            handler=estimate_vps_ram,
        )
    )
    registry.register(
        ToolDefinition(
            name="validate_adr_slug",
            description="Validate an ADR markdown filename against NNNN-kebab-case.md convention.",
            input_schema={
                "type": "object",
                "required": ["filename"],
                "properties": {"filename": {"type": "string"}},
            },
            handler=validate_adr_slug,
        )
    )
    registry.register(
        ToolDefinition(
            name="summarize_bounded_context",
            description="Return the 4-layer Modular DDD checklist for a named bounded context.",
            input_schema={
                "type": "object",
                "required": ["context_name"],
                "properties": {"context_name": {"type": "string"}},
            },
            handler=summarize_bounded_context,
        )
    )
    return registry
