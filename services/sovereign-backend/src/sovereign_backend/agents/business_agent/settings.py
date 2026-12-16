"""
Settings management for Step 67: Sovereign Business and Email Agent.
Disabled by default; enabling never creates a mailbox connection or send permission.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sovereign_backend.agents.business_agent.models import (
    BusinessAgentSettings,
    BusinessAgentSettingsUpdate,
)

DEFAULT_BUSINESS_AGENT_SETTINGS = BusinessAgentSettings(
    settings_id="default",
    enabled=False,
    prefer_local_models=True,
    allow_external_with_approval=False,
    require_recipient_review=True,
    block_restricted_external=True,
)


def merge_settings(
    current: BusinessAgentSettings,
    patch: BusinessAgentSettingsUpdate,
) -> BusinessAgentSettings:
    data = current.model_dump()
    for key, value in patch.model_dump(exclude_none=True).items():
        data[key] = value
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    return BusinessAgentSettings(**data)
