"""
Settings management for Sovereign General Assistant (Step 64).
Disabled by default; enabling does not grant blanket permissions.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sovereign_backend.agents.general_assistant.models import (
    GeneralAssistantSettings,
    GeneralAssistantSettingsUpdate,
)

DEFAULT_GENERAL_ASSISTANT_SETTINGS = GeneralAssistantSettings(
    settings_id="default",
    enabled=False,
    default_mode_preference="auto",
    prefer_local_models=True,
    allow_external_with_approval=False,
    allow_session_memory_default=True,
    allow_long_term_memory_default=False,
    allow_project_memory_default=False,
    allow_rag_default=False,
    allow_tool_proposals_default=True,
    clarification_threshold=0.65,
    max_plan_steps=12,
    strict_high_risk_boundaries=True,
)


def merge_settings(
    current: GeneralAssistantSettings,
    patch: GeneralAssistantSettingsUpdate,
) -> GeneralAssistantSettings:
    """Apply partial settings update without granting implicit blanket permissions."""
    data = current.model_dump()
    for key, value in patch.model_dump(exclude_none=True).items():
        data[key] = value
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    return GeneralAssistantSettings(**data)
