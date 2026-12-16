"""
Marketing goal helper for Step 69.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_marketing_goal(
    project_id: str, goal_type: str, description: str, target_metric: str
) -> dict[str, Any]:
    return {
        "marketing_goal_id": f"mgoal-{uuid.uuid4().hex[:12]}",
        "project_id": project_id,
        "goal_type": goal_type,
        "description": description,
        "target_metric": target_metric,
        "confidence": "qualitative",
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
