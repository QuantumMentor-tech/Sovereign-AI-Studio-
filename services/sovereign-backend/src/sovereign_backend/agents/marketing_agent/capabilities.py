"""
Capability declarations for Step 69: Sovereign SEO and Digital Marketing Agent.
"""
from __future__ import annotations

from sovereign_backend.agents.marketing_agent.policy import (
    EXCLUDED_CAPABILITIES,
    load_marketing_agent_manifest,
)


def list_capabilities() -> list[str]:
    return list(load_marketing_agent_manifest().get("capabilities", []))


def list_excluded_capabilities() -> list[str]:
    return list(EXCLUDED_CAPABILITIES)
