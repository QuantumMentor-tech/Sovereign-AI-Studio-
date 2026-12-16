"""
Internal-link recommendation helper for Step 69 (never injects links automatically).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_internal_link_plan(
    project_id: str, source_page: str, target_page: str, anchor: str, reason: str
) -> dict[str, Any]:
    return {
        "internal_link_plan_id": f"mlink-{uuid.uuid4().hex[:12]}",
        "project_id": project_id,
        "source_page": source_page,
        "target_page": target_page,
        "recommended_anchor": anchor,
        "reason": reason,
        "status": "proposed",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
