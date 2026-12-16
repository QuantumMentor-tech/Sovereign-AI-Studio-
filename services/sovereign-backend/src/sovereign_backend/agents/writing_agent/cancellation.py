"""
Safe cancellation helper for Step 66: Sovereign Writing and Publishing Agent.
"""
from __future__ import annotations

from datetime import datetime, timezone


def cancel_writing_task_record(task_id: str) -> dict[str, str]:
    return {
        "task_id": task_id,
        "status": "cancelled",
        "cancelled_at": datetime.now(timezone.utc).isoformat(),
    }
