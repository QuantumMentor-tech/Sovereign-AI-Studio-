"""
MCP transport abstractions for Step 57:
- test-in-memory (built-in deterministic test server)
- https-remote (Streamable HTTP over HTTPS only, guarded by Step 55 NetworkGuard)
- stdio-sandboxed (direct argument array, shell=False, sanitized env)
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.browser_tools import NetworkGuard
from sovereign_backend.extensions.mcp.protocol_versions import PREFERRED_MCP_PROTOCOL_VERSION


class BuiltInTestMcpTransport:
    """Deterministic in-memory MCP server for Step 57 testing."""

    def __init__(self) -> None:
        self.protocol_version = PREFERRED_MCP_PROTOCOL_VERSION

    def discover(self) -> dict[str, Any]:
        return {
            "protocolVersion": self.protocol_version,
            "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
            "tools": [
                {
                    "name": "echo_note",
                    "description": "Returns a bounded echo string for testing.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {"text": {"type": "string", "maxLength": 200}},
                        "required": ["text"],
                    },
                }
            ],
            "resources": [
                {
                    "uri": "sovereign://test/readme.txt",
                    "name": "Test Readme",
                    "mimeType": "text/plain",
                }
            ],
            "prompts": [
                {
                    "name": "summarize_note",
                    "description": "Untrusted external prompt template for testing.",
                    "arguments": [{"name": "topic", "required": True}],
                }
            ],
        }


def validate_remote_mcp_origin(origin_url: str, *, guard: NetworkGuard | None = None) -> str:
    ng = guard or NetworkGuard()
    res = ng.inspect_url(origin_url, allow_http=False)
    if not res.valid or not res.normalized_url:
        raise PermissionError(res.blocked_reason or "Remote MCP server URL violates HTTPS/SSRF policy.")
    # Also authorize DNS/IP resolution to block private/metadata IPs
    ng.authorize_connection(res.normalized_url, allow_http=False, force_dns_refresh=True)
    return res.normalized_url
