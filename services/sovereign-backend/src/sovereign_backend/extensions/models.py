"""
Core domain models, states, and limits for Step 57:
MCP, Plugin, Permission, and Audit Framework.
"""
from __future__ import annotations

from datetime import datetime, timezone

EXTENSION_FRAMEWORK_VERSION = "1.0.0"
SOVEREIGN_STUDIO_VERSION = "0.1.0"

MCP_TRUST_STATES: frozenset[str] = frozenset({
    "built-in",
    "signed-trusted",
    "signed-untrusted",
    "unsigned",
    "quarantined",
    "revoked",
    "invalid",
})

MCP_LIFECYCLE_STATES: frozenset[str] = frozenset({
    "registered",
    "validating",
    "disabled",
    "connecting",
    "connected",
    "degraded",
    "disconnecting",
    "disconnected",
    "failed",
    "quarantined",
    "revoked",
    "invalid",
})

MCP_TRANSPORT_TYPES: frozenset[str] = frozenset({
    "stdio-sandboxed",
    "https-remote",
    "test-in-memory",
})

PLUGIN_STATES: frozenset[str] = frozenset({
    "discovered",
    "quarantined",
    "validating",
    "compatible",
    "incompatible",
    "disabled",
    "enabled",
    "degraded",
    "failed",
    "revoked",
    "uninstalling",
    "uninstalled",
    "invalid",
})

PLUGIN_RUNTIME_TYPES: frozenset[str] = frozenset({
    "declarative",
    "sandboxed-python",
    "sandboxed-node",
    "mcp-server-package",
    "future-native",
})

AVAILABLE_PLUGIN_RUNTIMES: frozenset[str] = frozenset({
    "declarative",
    "mcp-server-package",
})

SIGNATURE_STATES: frozenset[str] = frozenset({
    "built-in-signature",
    "trusted-publisher-signature",
    "untrusted-valid-signature",
    "missing-signature",
    "invalid-signature",
    "revoked-signature",
})

MAX_MCP_TOOLS_PER_SERVER = 500
MAX_MCP_RESOURCES_PER_SERVER = 5000
MAX_MCP_PROMPTS_PER_SERVER = 500
MAX_CAPABILITY_DOC_BYTES = 2 * 1024 * 1024
MAX_NAME_CHARS = 200
MAX_DESCRIPTION_CHARS = 5000
MAX_TOOL_SCHEMA_BYTES = 256 * 1024
MAX_NOTIFICATIONS_PER_SEC = 20

MAX_PLUGIN_PACKAGE_BYTES = 100 * 1024 * 1024
MAX_PLUGIN_EXTRACTED_BYTES = 250 * 1024 * 1024
MAX_PLUGIN_FILES = 5000
MAX_PLUGIN_PATH_CHARS = 500
MAX_CRASHES_BEFORE_QUARANTINE = 3


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
