"""
User-supplied / parsed-EML recipient helpers for Step 67 (no directory lookup).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sovereign_backend.agents.business_agent.models import RecipientRecord


def normalize_recipients(items: list[RecipientRecord]) -> list[RecipientRecord]:
    now = datetime.now(timezone.utc).isoformat()
    out: list[RecipientRecord] = []
    for r in items:
        out.append(
            r.model_copy(
                update={
                    "recipient_id": r.recipient_id or f"brec-{uuid.uuid4().hex[:10]}",
                    "created_at": r.created_at or now,
                }
            )
        )
    return out
