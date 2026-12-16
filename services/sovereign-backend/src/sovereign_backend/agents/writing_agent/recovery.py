"""
Restart recovery for Step 66: Sovereign Writing and Publishing Agent.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.connection import open_connection


def recover_writing_projects_on_startup(db_path: Path) -> int:
    now = datetime.now(timezone.utc).isoformat()
    try:
        with open_connection(db_path) as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_writing_projects
                SET status = 'ready-for-user-review',
                    updated_at = ?
                WHERE status IN ('drafting', 'editorial-review', 'fact-check')
                """,
                (now,),
            )
            conn.commit()
            return cur.rowcount
    except sqlite3.Error:
        return 0
