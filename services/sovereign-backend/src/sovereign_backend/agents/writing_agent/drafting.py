"""
Draft generation and content-digest helpers for Step 66.
"""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone

from sovereign_backend.agents.writing_agent.models import (
    DraftRecord,
    OriginalityState,
)


def compute_digest(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def build_initial_draft(
    *,
    writing_project_id: str,
    outline_id: str | None,
    content: str,
    change_summary: str,
    originality_state: OriginalityState,
) -> DraftRecord:
    now = datetime.now(timezone.utc).isoformat()
    return DraftRecord(
        draft_id=f"wdraft-{uuid.uuid4().hex[:12]}",
        writing_project_id=writing_project_id,
        outline_id=outline_id,
        current_revision=1,
        status="drafting",
        content=content,
        content_digest=compute_digest(content),
        change_summary=change_summary,
        editorial_state="pending",
        citation_state="pending",
        originality_state=originality_state,
        created_at=now,
        updated_at=now,
    )
