"""
Capability declarations for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations

from sovereign_backend.agents.coding_agent.policy import (
    EXCLUDED_CAPABILITIES,
    load_coding_agent_manifest,
)


def list_capabilities() -> list[str]:
    manifest = load_coding_agent_manifest()
    return list(manifest.get("capabilities", []))


def list_excluded_capabilities() -> list[str]:
    return list(EXCLUDED_CAPABILITIES)


def supports_capability(capability: str) -> bool:
    return capability in list_capabilities() and capability not in EXCLUDED_CAPABILITIES
