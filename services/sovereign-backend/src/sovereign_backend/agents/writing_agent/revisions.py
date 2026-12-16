"""
Immutable draft-revision helper for Step 66.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sovereign_backend.agents.writing_agent.drafting import compute_digest
from sovereign_backend.agents.writing_agent.models import DraftRecord, OriginalityState


def create_next_revision(
    *,
    current: DraftRecord,
    new_content: str,
    change_summary: str,
    originality_state: OriginalityState,
) -> tuple[str, int, str, DraftRecord]:
    now = datetime.now(timezone.utc).isoformat()
    next_rev = current.current_revision + 1
    digest = compute_digest(new_content)
    rev_id = f"wdrev-{uuid.uuid4().hex[:12]}"
    updated = current.model_copy(
        update={
            "current_revision": next_rev,
            "content": new_content,
            "content_digest": digest,
            "change_summary": change_summary,
            "originality_state": originality_state,
            "updated_at": now,
        }
    )
    return rev_id, next_rev, digest, updated
