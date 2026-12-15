"""
Pinned official MCP protocol versions for Step 57.
Current latest stateless spec: 2026-07-28; explicit legacy compatibility: 2025-11-25.
Unknown or future versions are rejected.
"""
from __future__ import annotations

PREFERRED_MCP_PROTOCOL_VERSION = "2026-07-28"
SUPPORTED_MCP_PROTOCOL_VERSIONS: frozenset[str] = frozenset({
    "2026-07-28",
    "2025-11-25",
})


class UnsupportedMcpProtocolError(ValueError):
    """Raised when an MCP server uses an unsupported or unpinned protocol version."""


def validate_mcp_protocol_version(version: str) -> str:
    clean = (version or "").strip()
    if clean not in SUPPORTED_MCP_PROTOCOL_VERSIONS:
        raise UnsupportedMcpProtocolError(
            f"MCP protocol version '{clean}' is not supported. Allowed: {sorted(SUPPORTED_MCP_PROTOCOL_VERSIONS)}."
        )
    return clean
