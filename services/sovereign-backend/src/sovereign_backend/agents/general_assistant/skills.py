"""
Skill manifest lookup for Sovereign General Assistant (Step 64).
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.agents.general_assistant.policy import load_general_assistant_manifest


def list_skills() -> list[dict[str, Any]]:
    manifest = load_general_assistant_manifest()
    return list(manifest.get("skills", []))


def get_skill(skill_id: str) -> dict[str, Any] | None:
    for skill in list_skills():
        if skill.get("skill_id") == skill_id:
            return skill
    return None
