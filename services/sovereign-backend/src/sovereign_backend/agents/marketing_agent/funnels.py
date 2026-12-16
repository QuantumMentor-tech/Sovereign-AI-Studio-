"""
Conversion-funnel planning helper for Step 69.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_funnel_plan(project_id: str, stages: list[str] | None = None) -> dict[str, Any]:
    return {
        "funnel_plan_id": f"mfun-{uuid.uuid4().hex[:12]}",
        "project_id": project_id,
        "stages": stages or ["Awareness", "Consideration", "Evaluation", "Onboarding"],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
