"""
Metadata draft helper for Step 69.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_metadata_draft(
    project_id: str, page_reference: str, title: str, meta_description: str
) -> dict[str, Any]:
    return {
        "metadata_draft_id": f"mmeta-{uuid.uuid4().hex[:12]}",
        "project_id": project_id,
        "page_reference": page_reference,
        "title": title[:70],
        "meta_description": meta_description[:160],
        "claim_review_state": "pending",
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
