"""
Restart recovery for Step 68: Sovereign Research Agent.
Marks active research projects interrupted without resuming public browsing.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.connection import open_connection


def recover_research_projects_on_startup(db_path: Path) -> int:
    now = datetime.now(timezone.utc).isoformat()
    try:
        with open_connection(db_path) as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_research_projects
                SET status = 'source-review',
                    updated_at = ?
                WHERE status IN ('researching', 'synthesis')
                """,
                (now,),
            )
            conn.commit()
            return cur.rowcount
    except sqlite3.Error:
        return 0
