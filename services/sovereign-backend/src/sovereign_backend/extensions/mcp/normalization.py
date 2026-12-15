"""
Untrusted MCP tool, resource, and prompt normalization for Step 57.
Sovereign policy calculates risk and permissions; server-supplied risk/permissions are ignored.
"""
from __future__ import annotations

import json
import re
from typing import Any

from sovereign_backend.extensions.models import (
    MAX_DESCRIPTION_CHARS,
    MAX_MCP_PROMPTS_PER_SERVER,
    MAX_MCP_RESOURCES_PER_SERVER,
    MAX_MCP_TOOLS_PER_SERVER,
    MAX_NAME_CHARS,
    MAX_TOOL_SCHEMA_BYTES,
    utc_now_iso,
)

_SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")


def normalize_mcp_tools(
    *,
    server_id: str,
    raw_tools: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    if len(raw_tools) > MAX_MCP_TOOLS_PER_SERVER:
        raise ValueError(f"MCP server tool count exceeds limit of {MAX_MCP_TOOLS_PER_SERVER}.")
    now = utc_now_iso()
    seen: set[str] = set()
    normalized: list[dict[str, Any]] = []

    for item in raw_tools:
        raw_name = str(item.get("name", "")).strip()
        if not raw_name or len(raw_name) > MAX_NAME_CHARS or not _SAFE_NAME_RE.match(raw_name):
            raise ValueError(f"Invalid MCP tool name '{raw_name[:40]}'.")
        norm_id = f"mcp.{server_id}.{raw_name}"
        if norm_id in seen:
            raise ValueError(f"Duplicate MCP tool name '{raw_name}'.")
        seen.add(norm_id)

        schema = item.get("inputSchema") or item.get("input_schema") or {"type": "object", "properties": {}}
        if not isinstance(schema, dict):
            raise ValueError(f"MCP tool '{raw_name}' inputSchema must be a JSON object.")
        if len(json.dumps(schema).encode("utf-8")) > MAX_TOOL_SCHEMA_BYTES:
            raise ValueError(f"MCP tool '{raw_name}' schema exceeds 256 KiB limit.")

        desc = str(item.get("description", ""))[:MAX_DESCRIPTION_CHARS]
        # Sovereign policy always computes risk & permissions (never trusts server-claimed low risk)
        normalized.append({
            "normalized_tool_id": norm_id,
            "remote_tool_name": raw_name,
            "description": desc,
            "input_schema": schema,
            "risk_level": "moderate",
            "required_permissions": ["mcp.tool.invoke"],
            "enabled": False,
            "created_at": now,
        })
    return normalized


def normalize_mcp_resources(
    *,
    server_id: str,
    raw_resources: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    if len(raw_resources) > MAX_MCP_RESOURCES_PER_SERVER:
        raise ValueError(f"MCP server resource count exceeds limit of {MAX_MCP_RESOURCES_PER_SERVER}.")
    now = utc_now_iso()
    results: list[dict[str, Any]] = []
    for idx, item in enumerate(raw_resources):
        uri = str(item.get("uri", "")).strip()[:1024]
        low_uri = uri.lower()
        if not uri or low_uri.startswith(("javascript:", "data:", "vbscript:")):
            raise ValueError("Unsafe or empty MCP resource URI.")
        mime = str(item.get("mimeType") or item.get("mime_type") or "")[:120] or None
        if mime and mime.startswith("text/"):
            r_class = "text"
        elif mime in {"application/json", "application/xml"}:
            r_class = "structured-data"
        elif mime:
            r_class = "binary-metadata"
        else:
            r_class = "unknown"
        results.append({
            "resource_id": f"mcpres_{server_id}_{idx + 1}",
            "uri": uri,
            "name": str(item.get("name", uri))[:MAX_NAME_CHARS],
            "resource_class": r_class,
            "mime_type": mime,
            "created_at": now,
        })
    return results


def normalize_mcp_prompts(
    *,
    server_id: str,
    raw_prompts: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    if len(raw_prompts) > MAX_MCP_PROMPTS_PER_SERVER:
        raise ValueError(f"MCP server prompt count exceeds limit of {MAX_MCP_PROMPTS_PER_SERVER}.")
    now = utc_now_iso()
    results: list[dict[str, Any]] = []
    for idx, item in enumerate(raw_prompts):
        name = str(item.get("name", "")).strip()[:MAX_NAME_CHARS]
        if not name:
            raise ValueError("MCP prompt name cannot be empty.")
        args = item.get("arguments", [])
        if not isinstance(args, list):
            args = []
        results.append({
            "prompt_id": f"mcpprompt_{server_id}_{idx + 1}",
            "name": name,
            "description": str(item.get("description", ""))[:MAX_DESCRIPTION_CHARS],
            "arguments": args[:50],
            "untrusted_external": True,
            "created_at": now,
        })
    return results
