"""
Capability declarations for Sovereign General Assistant (Step 64).
"""
from __future__ import annotations

from sovereign_backend.agents.general_assistant.policy import load_general_assistant_manifest


def list_capabilities() -> list[str]:
    manifest = load_general_assistant_manifest()
    return list(manifest.get("capabilities", []))


def supports_capability(capability: str) -> bool:
    return capability in list_capabilities()
