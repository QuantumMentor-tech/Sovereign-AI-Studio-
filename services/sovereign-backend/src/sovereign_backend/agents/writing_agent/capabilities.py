"""
Capability declarations for Step 66: Sovereign Writing and Publishing Agent.
"""
from __future__ import annotations

from sovereign_backend.agents.writing_agent.policy import (
    PUBLICATION_BLOCKLIST,
    load_writing_agent_manifest,
)


def list_capabilities() -> list[str]:
    return list(load_writing_agent_manifest().get("capabilities", []))


def list_publication_blocklist() -> list[str]:
    return list(PUBLICATION_BLOCKLIST)
