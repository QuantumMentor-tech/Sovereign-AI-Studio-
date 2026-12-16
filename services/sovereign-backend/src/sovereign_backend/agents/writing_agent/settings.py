"""
Settings management for Step 66: Sovereign Writing and Publishing Agent.
Disabled by default; enabling never grants publication, email-send, or CMS permissions.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sovereign_backend.agents.writing_agent.models import (
    WritingAgentSettings,
    WritingAgentSettingsUpdate,
)

DEFAULT_WRITING_AGENT_SETTINGS = WritingAgentSettings(
    settings_id="default",
    enabled=False,
    prefer_local_models=True,
    allow_external_with_approval=False,
    require_outline_for_long_form=True,
    max_quote_words=60,
)


def merge_settings(
    current: WritingAgentSettings,
    patch: WritingAgentSettingsUpdate,
) -> WritingAgentSettings:
    data = current.model_dump()
    for key, value in patch.model_dump(exclude_none=True).items():
        data[key] = value
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    return WritingAgentSettings(**data)
