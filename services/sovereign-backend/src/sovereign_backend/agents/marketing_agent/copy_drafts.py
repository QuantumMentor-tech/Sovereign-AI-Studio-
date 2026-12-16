"""
Marketing copy-draft helper for Step 69 (draft only, no sending or posting).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_copy_draft(project_id: str, channel: str, content: str) -> dict[str, Any]:
    return {
        "copy_draft_id": f"mcopy-{uuid.uuid4().hex[:12]}",
        "project_id": project_id,
        "channel": channel,
        "content": content,
        "risk": "moderate",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
