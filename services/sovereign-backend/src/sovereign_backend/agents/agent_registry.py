"""
Agent Registry helper (Step 46).
"""
from __future__ import annotations

from sovereign_backend.agents.models import AgentDefinitionRecord, AgentVersionRecord
from sovereign_backend.agents.repository import AgentRegistryRepository


class AgentRegistry:
    def __init__(self, repo: AgentRegistryRepository) -> None:
        self._repo = repo

    def list_agents(self) -> list[AgentDefinitionRecord]:
        return self._repo.list_agents()

    def get_agent(self, agent_id: str) -> AgentDefinitionRecord | None:
        return self._repo.get_agent(agent_id)

    def list_versions(self, agent_id: str) -> list[AgentVersionRecord]:
        return self._repo.list_agent_versions(agent_id)
