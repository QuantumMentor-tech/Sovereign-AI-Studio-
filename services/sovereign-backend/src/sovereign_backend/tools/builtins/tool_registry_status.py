"""
Built-in safe diagnostic tool: `system.tool-registry-status` (Step 51).
Returns sanitized registry health, counts, and protocol version without
exposing file paths, raw manifests, stack traces, or credentials.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.tools.protocol_versions import TOOL_PROTOCOL_VERSION


async def run_tool_registry_status(
    _input: dict[str, Any],
    *,
    registry: Any,
) -> dict[str, Any]:
    health = registry.get_health()
    return {
        "protocol_version": TOOL_PROTOCOL_VERSION,
        "total_tools": health["total_tools"],
        "enabled_tools": health["enabled_tools"],
        "valid_tools": health["valid_tools"],
        "invalid_tools": health["invalid_tools"],
        "unavailable_tools": health["unavailable_tools"],
        "health_status": health["health_status"],
    }
