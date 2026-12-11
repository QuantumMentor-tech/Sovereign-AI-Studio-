"""
Skill Manifest Registry helper (Step 46).
"""
from __future__ import annotations

from sovereign_backend.agents.models import SkillDefinitionRecord, SkillVersionRecord
from sovereign_backend.agents.repository import AgentRegistryRepository


class SkillRegistry:
    def __init__(self, repo: AgentRegistryRepository) -> None:
        self._repo = repo

    def list_skills(self) -> list[SkillDefinitionRecord]:
        return self._repo.list_skills()

    def get_skill(self, skill_id: str) -> SkillDefinitionRecord | None:
        return self._repo.get_skill(skill_id)

    def list_versions(self, skill_id: str) -> list[SkillVersionRecord]:
        return self._repo.list_skill_versions(skill_id)
