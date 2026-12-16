"""
Skill manifest lookup for Step 67: Sovereign Business and Email Agent.
"""
from __future__ import annotations

from sovereign_backend.agents.business_agent.policy import load_business_agent_manifest


def list_skills() -> list[str]:
    return list(load_business_agent_manifest().get("skills", []))
