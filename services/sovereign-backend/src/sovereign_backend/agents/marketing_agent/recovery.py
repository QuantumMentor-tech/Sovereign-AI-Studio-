"""
Restart recovery for Step 69: Sovereign SEO and Digital Marketing Agent.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from sovereign_backend.database.connection import open_connection


def recover_marketing_on_startup(db_path: Path) -> int:
    try:
        with open_connection(db_path) as conn:
            cur = conn.execute(
                "UPDATE sovereign_content_calendars SET status = 'draft' WHERE status != 'draft'"
            )
            conn.commit()
            return cur.rowcount
    except sqlite3.Error:
        return 0
