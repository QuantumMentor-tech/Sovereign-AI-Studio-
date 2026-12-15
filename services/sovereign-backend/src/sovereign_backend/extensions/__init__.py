"""
Step 57: MCP, Plugin, Permission, and Audit Framework package.
"""
from sovereign_backend.extensions.compatibility import evaluate_plugin_compatibility
from sovereign_backend.extensions.models import (
    AVAILABLE_PLUGIN_RUNTIMES,
    EXTENSION_FRAMEWORK_VERSION,
    MCP_LIFECYCLE_STATES,
    MCP_TRANSPORT_TYPES,
    MCP_TRUST_STATES,
    PLUGIN_RUNTIME_TYPES,
    PLUGIN_STATES,
    SIGNATURE_STATES,
)
from sovereign_backend.extensions.permissions import (
    ALLOWED_EXTENSION_PERMISSIONS,
    FORBIDDEN_EXTENSION_PERMISSIONS,
    ExtensionPermissionError,
    diff_permission_expansion,
    validate_extension_permissions,
)
from sovereign_backend.extensions.service import ExtensionsService

__all__ = [
    "ALLOWED_EXTENSION_PERMISSIONS",
    "AVAILABLE_PLUGIN_RUNTIMES",
    "EXTENSION_FRAMEWORK_VERSION",
    "ExtensionPermissionError",
    "ExtensionsService",
    "FORBIDDEN_EXTENSION_PERMISSIONS",
    "MCP_LIFECYCLE_STATES",
    "MCP_TRANSPORT_TYPES",
    "MCP_TRUST_STATES",
    "PLUGIN_RUNTIME_TYPES",
    "PLUGIN_STATES",
    "SIGNATURE_STATES",
    "diff_permission_expansion",
    "evaluate_plugin_compatibility",
    "validate_extension_permissions",
]
