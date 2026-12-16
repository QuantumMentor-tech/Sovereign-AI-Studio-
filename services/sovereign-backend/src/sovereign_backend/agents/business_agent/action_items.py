"""
Action item extraction & lifecycle for Step 67 (proposed until user-confirmed).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.business_agent.models import (
    ActionItemStatus,
    CreateActionItemRequest,
)


def build_action_item(req: CreateActionItemRequest) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    return {
        "action_item_id": f"bact-{uuid.uuid4().hex[:12]}",
        "project_id": req.project_id,
        "source_type": req.source_type,
        "source_id": req.source_id,
        "title": req.title,
        "description": req.description,
        "owner": req.owner,
        "due_date": req.due_date,
        "priority": req.priority,
        "status": ActionItemStatus.PROPOSED.value,
        "confidence": 0.85,
        "verification_state": "unverified",
        "revision": 1,
        "created_at": now,
        "updated_at": now,
    }
