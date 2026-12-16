"""
Restart recovery for Step 65: Sovereign Coding Agent.
Marks active coding tasks interrupted on startup; never resumes, reruns tests, or commits automatically.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.connection import open_connection


def recover_coding_tasks_on_startup(db_path: Path) -> int:
    now = datetime.now(timezone.utc).isoformat()
    active_states = ("analyzing", "proposing-changes", "testing", "reviewing")
    placeholders = ",".join("?" for _ in active_states)
    try:
        with open_connection(db_path) as conn:
            cur = conn.execute(
                f"""
                UPDATE sovereign_coding_tasks
                SET state = 'blocked',
                    updated_at = ?
                WHERE state IN ({placeholders})
                """,
                (now, *active_states),
            )
            conn.commit()
            return cur.rowcount
    except sqlite3.Error:
        return 0
