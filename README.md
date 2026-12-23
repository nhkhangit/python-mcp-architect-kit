# Python MCP Architect Kit (Modular DDD)

[![Python MCP CI](https://github.com/nhkhangit/python-mcp-architect-kit/actions/workflows/python-ci.yml/badge.svg)](https://github.com/nhkhangit/python-mcp-architect-kit/actions/workflows/python-ci.yml)
[![InsightManager Case Study](https://img.shields.io/badge/Case%20Study-insight.geometal.store-7c3aed?style=flat-square)](https://insight.geometal.store/insight/)

A clean, transport-agnostic **Model Context Protocol (MCP)** starter kit in Python following **4-Layer Modular DDD** (`domain -> application -> infrastructure -> interfaces`) — distilled by **Khang Nguyen** (*Solution Architect, Geometal*).

---

## Modular DDD Layering

```mermaid
flowchart LR
    Stdio["interfaces/stdio_server.py"] --> App["application/registry.py\n(ToolRegistry + McpDispatcher)"]
    Http["interfaces/fastapi_adapter.py"] --> App
    App --> Domain["domain/tool_contract.py\n(ToolDefinition · ToolResult)"]
    Infra["infrastructure/builtin_tools.py\n(3 Architect MCP Tools)"] --> Domain
```

The same dispatcher can serve more than one transport. Trace where each adapter attaches the caller’s identity in the [InsightManager HTTP and SSE architecture diagram (Vietnamese)](https://arch.geometal.store/blueprints/insight-ai-agent-mcp-server-architecture).

## Included Architect MCP Tools

1. `estimate_vps_ram`: Calculates steady-state memory footprint for Rust + Python + PostgreSQL stacks against a 1 GB VPS ceiling.
2. `validate_adr_slug`: Validates Architecture Decision Record filenames (`NNNN-kebab-case.md`).
3. `summarize_bounded_context`: Generates the 4-layer DDD structure contract for a new bounded context.

## Quick Verification

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```
