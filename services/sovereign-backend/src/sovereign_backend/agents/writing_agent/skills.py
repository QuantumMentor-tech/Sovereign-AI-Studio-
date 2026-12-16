"""
Skill manifest lookup for Step 66: Sovereign Writing and Publishing Agent.
"""
from __future__ import annotations

from sovereign_backend.agents.writing_agent.policy import load_writing_agent_manifest


def list_skills() -> list[str]:
    return list(load_writing_agent_manifest().get("skills", []))
