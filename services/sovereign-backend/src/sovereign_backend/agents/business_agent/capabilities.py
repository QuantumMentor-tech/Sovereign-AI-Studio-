"""
Capability declarations for Step 67: Sovereign Business and Email Agent.
"""
from __future__ import annotations

from sovereign_backend.agents.business_agent.policy import (
    EXCLUDED_CAPABILITIES,
    load_business_agent_manifest,
)


def list_capabilities() -> list[str]:
    return list(load_business_agent_manifest().get("capabilities", []))


def list_excluded_capabilities() -> list[str]:
    return list(EXCLUDED_CAPABILITIES)
