"""
Skill manifest lookup for Step 68: Sovereign Research Agent.
"""
from __future__ import annotations

from sovereign_backend.agents.research_agent.policy import load_research_agent_manifest


def list_skills() -> list[str]:
    return list(load_research_agent_manifest().get("skills", []))
