"""
Project memory settings and archive/restore policy helpers for Step 60.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.memory.project.models import (
    DEFAULT_PROJECT_BUDGET_RATIO,
    HARD_MAX_COMBINED_BUDGET_RATIO,
)


def normalize_project_settings(raw: dict[str, Any]) -> dict[str, Any]:
    proj_ratio = float(raw.get("project_budget_ratio", DEFAULT_PROJECT_BUDGET_RATIO))
    comb_ratio = float(raw.get("combined_budget_ratio", HARD_MAX_COMBINED_BUDGET_RATIO))
    proj_ratio = min(max(0.0, proj_ratio), DEFAULT_PROJECT_BUDGET_RATIO)
    comb_ratio = min(max(proj_ratio, comb_ratio), HARD_MAX_COMBINED_BUDGET_RATIO)
    return {
        "project_id": raw["project_id"],
        "enabled": bool(raw.get("enabled", True)),
        "automatic_context_use": bool(raw.get("automatic_context_use", True)),
        "project_budget_ratio": proj_ratio,
        "combined_budget_ratio": comb_ratio,
        "archived": bool(raw.get("archived", False)),
        "revision": int(raw.get("revision", 1)),
        "updated_at": raw["updated_at"],
    }
