"""
Plugin manifest schema validation and UI/in-process prohibition checks for Step 57.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any

from sovereign_backend.extensions.compatibility import evaluate_plugin_compatibility
from sovereign_backend.extensions.permissions import validate_extension_permissions

_PLUGIN_ID_RE = re.compile(r"^[a-z0-9]+(?:\.[a-z0-9_-]+)+$")


class PluginManifestError(ValueError):
    """Raised when a plugin manifest fails schema, permission, or compatibility validation."""


def validate_plugin_manifest(manifest: dict[str, Any]) -> tuple[dict[str, Any], str]:
    required_fields = (
        "plugin_id",
        "display_name",
        "publisher",
        "manifest_version",
        "implementation_version",
        "runtime_type",
        "permissions",
    )
    for field in required_fields:
        if field not in manifest:
            raise PluginManifestError(f"Missing required manifest field '{field}'.")

    plugin_id = str(manifest["plugin_id"]).strip()
    if not _PLUGIN_ID_RE.match(plugin_id) or len(plugin_id) > 120:
        raise PluginManifestError(
            "plugin_id must be lowercase reverse-domain style (e.g. 'org.sovereign.sample')."
        )

    # Prohibitions: no UI/renderer/in-process contributions
    for forbidden_key in ("renderer_bundle", "ui_components", "electron_preload", "in_process_module", "install_hook"):
        if forbidden_key in manifest:
            raise PluginManifestError(f"Prohibited manifest key '{forbidden_key}' detected.")

    perms_raw = manifest.get("permissions", [])
    if not isinstance(perms_raw, list):
        raise PluginManifestError("permissions must be a list.")
    clean_perms = validate_extension_permissions([str(p) for p in perms_raw])

    compat, reasons = evaluate_plugin_compatibility(manifest)
    if not compat:
        raise PluginManifestError("; ".join(reasons))

    normalized = dict(manifest)
    normalized["plugin_id"] = plugin_id
    normalized["permissions"] = clean_perms
    canonical = json.dumps(normalized, sort_keys=True, separators=(",", ":")).encode("utf-8")
    manifest_checksum = hashlib.sha256(canonical).hexdigest()
    return normalized, manifest_checksum
