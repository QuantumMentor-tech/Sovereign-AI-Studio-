"""
Settings management for Step 68: Sovereign Research Agent.
Disabled by default; enabling does not enable browser research automatically.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sovereign_backend.agents.research_agent.models import (
    ResearchAgentSettings,
    ResearchAgentSettingsUpdate,
)

DEFAULT_RESEARCH_AGENT_SETTINGS = ResearchAgentSettings(
    settings_id="default",
    enabled=False,
    allow_browser_research=False,
    prefer_local_models=True,
    allow_external_with_approval=False,
    max_sources=50,
    max_pages_per_domain=10,
    max_public_domains=20,
)


def merge_settings(
    current: ResearchAgentSettings,
    patch: ResearchAgentSettingsUpdate,
) -> ResearchAgentSettings:
    data = current.model_dump()
    for key, value in patch.model_dump(exclude_none=True).items():
        data[key] = value
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    return ResearchAgentSettings(**data)
