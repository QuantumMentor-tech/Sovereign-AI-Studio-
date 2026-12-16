"""
Settings management for Step 69: Sovereign SEO and Digital Marketing Agent.
Disabled by default; enabling never connects external accounts.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sovereign_backend.agents.marketing_agent.models import (
    MarketingAgentSettings,
    MarketingAgentSettingsUpdate,
)

DEFAULT_MARKETING_AGENT_SETTINGS = MarketingAgentSettings(
    settings_id="default",
    enabled=False,
    prefer_local_models=True,
    allow_external_with_approval=False,
    strict_ethical_marketing=True,
)


def merge_settings(
    current: MarketingAgentSettings,
    patch: MarketingAgentSettingsUpdate,
) -> MarketingAgentSettings:
    data = current.model_dump()
    for key, value in patch.model_dump(exclude_none=True).items():
        data[key] = value
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    return MarketingAgentSettings(**data)
