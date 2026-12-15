"""
Extension permission vocabulary, forbidden-permission blocking, and expansion diffing for Step 57.
"""
from __future__ import annotations

from typing import Any

ALLOWED_EXTENSION_PERMISSIONS: frozenset[str] = frozenset({
    "extension.metadata.read",
    "extension.invoke",
    "mcp.connect.local",
    "mcp.connect.remote",
    "mcp.tools.discover",
    "mcp.resources.discover",
    "mcp.prompts.discover",
    "mcp.tool.invoke",
    "mcp.resource.read",
    "mcp.prompt.use",
    "plugin.runtime.start",
    "plugin.workspace.read",
    "plugin.workspace.write-proposal",
    "plugin.network.public",
    "plugin.credential.use",
    "plugin.audit.read-own",
})

FORBIDDEN_EXTENSION_PERMISSIONS: frozenset[str] = frozenset({
    "plugin.database.direct",
    "plugin.renderer.inject",
    "plugin.main-process.execute",
    "plugin.backend.import",
    "plugin.credential.export",
    "plugin.all-workspaces",
    "plugin.private-network",
    "plugin.system.modify",
})


class ExtensionPermissionError(PermissionError):
    """Raised when an extension requests unknown or prohibited permissions."""


def validate_extension_permissions(permissions: list[str]) -> list[str]:
    clean: list[str] = []
    for p in permissions:
        if p in FORBIDDEN_EXTENSION_PERMISSIONS:
            raise ExtensionPermissionError(f"Prohibited extension permission '{p}' requested.")
        if p not in ALLOWED_EXTENSION_PERMISSIONS:
            raise ExtensionPermissionError(f"Unknown extension permission '{p}' is not in the allowlist.")
        if p not in clean:
            clean.append(p)
    return clean


def diff_permission_expansion(*, old_permissions: list[str], new_permissions: list[str]) -> dict[str, Any]:
    old_set = set(old_permissions)
    new_set = set(new_permissions)
    added = sorted(new_set - old_set)
    removed = sorted(old_set - new_set)
    return {
        "added_permissions": added,
        "removed_permissions": removed,
        "requires_new_approval": len(added) > 0,
    }
