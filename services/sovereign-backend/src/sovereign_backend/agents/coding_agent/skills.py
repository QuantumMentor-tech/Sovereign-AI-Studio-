"""
Skill manifest lookup for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations

from sovereign_backend.agents.coding_agent.policy import load_coding_agent_manifest


def list_skills() -> list[str]:
    manifest = load_coding_agent_manifest()
    return list(manifest.get("skills", []))
