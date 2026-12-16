"""
Settings management for Step 65: Sovereign Coding Agent.
Disabled by default; enabling grants zero repository/tool/provider permissions.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sovereign_backend.agents.coding_agent.models import (
    CodingAgentSettings,
    CodingAgentSettingsUpdate,
)

DEFAULT_CODING_AGENT_SETTINGS = CodingAgentSettings(
    settings_id="default",
    enabled=False,
    prefer_local_models=True,
    allow_external_with_approval=False,
    max_files_to_modify=20,
    max_files_to_create=20,
    max_files_to_quarantine=5,
    max_total_diff_lines=2000,
    max_execution_minutes=30,
    max_test_minutes=30,
    max_repair_cycles=2,
    require_independent_review_high=True,
)


def merge_settings(
    current: CodingAgentSettings,
    patch: CodingAgentSettingsUpdate,
) -> CodingAgentSettings:
    data = current.model_dump()
    for key, value in patch.model_dump(exclude_none=True).items():
        data[key] = value
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    return CodingAgentSettings(**data)
