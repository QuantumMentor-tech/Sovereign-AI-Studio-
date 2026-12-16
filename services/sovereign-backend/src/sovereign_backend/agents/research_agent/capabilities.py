"""
Capability declarations for Step 68: Sovereign Research Agent.
"""
from __future__ import annotations

from sovereign_backend.agents.research_agent.policy import (
    EXCLUDED_CAPABILITIES,
    load_research_agent_manifest,
)


def list_capabilities() -> list[str]:
    return list(load_research_agent_manifest().get("capabilities", []))


def list_excluded_capabilities() -> list[str]:
    return list(EXCLUDED_CAPABILITIES)
