"""
Skill manifest lookup for Step 69: Sovereign SEO and Digital Marketing Agent.
"""
from __future__ import annotations

from sovereign_backend.agents.marketing_agent.policy import load_marketing_agent_manifest


def list_skills() -> list[str]:
    return list(load_marketing_agent_manifest().get("skills", []))
