"""
Structured-data recommendation helper for Step 69 (draft only, requires validation).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_structured_data_recommendation(
    project_id: str, schema_type: str, draft_fields: dict[str, Any]
) -> dict[str, Any]:
    return {
        "rec_id": f"msd-{uuid.uuid4().hex[:12]}",
        "project_id": project_id,
        "schema_type": schema_type,
        "draft": draft_fields,
        "requires_validation": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
