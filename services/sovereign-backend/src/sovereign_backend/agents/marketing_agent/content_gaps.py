"""
Content-gap classification helper for Step 69.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_content_gap(
    project_id: str, topic: str, classification: str = "missing"
) -> dict[str, Any]:
    return {
        "content_gap_id": f"mcgap-{uuid.uuid4().hex[:12]}",
        "project_id": project_id,
        "topic": topic,
        "gap_classification": classification,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
