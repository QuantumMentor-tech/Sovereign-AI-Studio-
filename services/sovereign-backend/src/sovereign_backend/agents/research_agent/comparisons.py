"""
Comparison matrix builder for Step 68 (missing information remains missing).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_comparison_table(
    *,
    research_project_id: str,
    entities: list[str],
    criteria: list[str],
) -> dict[str, Any]:
    return {
        "comparison_id": f"rcmp-{uuid.uuid4().hex[:12]}",
        "research_project_id": research_project_id,
        "entities": entities,
        "criteria": criteria,
        "rows": [],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
