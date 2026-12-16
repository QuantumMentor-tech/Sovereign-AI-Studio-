"""
Restart recovery for Step 67: Sovereign Business and Email Agent.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.connection import open_connection


def recover_business_drafts_on_startup(db_path: Path) -> int:
    now = datetime.now(timezone.utc).isoformat()
    try:
        with open_connection(db_path) as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_business_email_drafts
                SET status = 'review-required',
                    updated_at = ?
                WHERE status = 'draft'
                """,
                (now,),
            )
            conn.commit()
            return cur.rowcount
    except sqlite3.Error:
        return 0
