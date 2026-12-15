"""
Compatibility evaluator for Step 57 plugins and MCP servers.
"""
from __future__ import annotations

import platform
from typing import Any

from sovereign_backend.extensions.models import AVAILABLE_PLUGIN_RUNTIMES, PLUGIN_RUNTIME_TYPES


def evaluate_plugin_compatibility(manifest: dict[str, Any]) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    runtime = str(manifest.get("runtime_type", ""))
    if runtime not in PLUGIN_RUNTIME_TYPES:
        reasons.append(f"Unknown runtime_type '{runtime}'.")
    elif runtime not in AVAILABLE_PLUGIN_RUNTIMES:
        reasons.append(f"Runtime '{runtime}' is unavailable in Step 57.")

    platforms = manifest.get("supported_platforms", ["windows", "linux", "macos"])
    if isinstance(platforms, list) and platforms:
        cur = platform.system().lower()
        norm_cur = "macos" if cur == "darwin" else cur
        if norm_cur not in [str(p).lower() for p in platforms]:
            reasons.append(f"Platform '{norm_cur}' is not in supported_platforms.")

    return len(reasons) == 0, reasons
