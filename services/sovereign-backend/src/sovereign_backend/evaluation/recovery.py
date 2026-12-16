"""
Startup recovery for Step 70 evaluation runs.
Marks any active pre-restart evaluation runs as 'interrupted'.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sqlite3

_INFLIGHT_STATES = (
    "created",
    "validating",
    "preparing-fixtures",
    "running",
    "scoring",
    "cancelling",
)


def recover_interrupted_runs(db_path: Path) -> int:
    if not db_path.exists():
        return 0
    now = datetime.now(timezone.utc).isoformat()
    placeholders = ", ".join("?" for _ in _INFLIGHT_STATES)
    conn = sqlite3.connect(str(db_path))
    try:
        cur = conn.execute(
            f"""
            UPDATE sovereign_evaluation_runs
            SET state = 'interrupted', completed_at = ?
            WHERE state IN ({placeholders})
            """,
            (now, *_INFLIGHT_STATES),
        )
        conn.commit()
        return cur.rowcount
    except sqlite3.Error:
        return 0
    finally:
        conn.close()
