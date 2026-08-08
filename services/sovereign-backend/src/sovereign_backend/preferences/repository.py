"""
Preferences repository — Step 26.
Uses Step 25 connection/transaction architecture.
"""
from __future__ import annotations
import logging
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.preferences.models import PREFERENCES_ID, PreferencesRecord

__all__ = ["PreferencesRepository"]

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class PreferencesRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def _row_to_record(self, row: object) -> PreferencesRecord:
        from sqlite3 import Row
        r = row  # type: ignore[assignment]
        return PreferencesRecord(
            preferences_id=r["preferences_id"],
            onboarding_completed=bool(r["onboarding_completed"]),
            sidebar_collapsed=bool(r["sidebar_collapsed"]),
            restore_last_route=bool(r["restore_last_route"]),
            last_route_id=r["last_route_id"],
            motion_preference=r["motion_preference"],
            revision=r["revision"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )

    def get(self) -> PreferencesRecord | None:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT preferences_id, onboarding_completed, sidebar_collapsed, "
                "restore_last_route, last_route_id, motion_preference, "
                "revision, created_at, updated_at "
                "FROM sovereign_user_preferences WHERE preferences_id = ?",
                (PREFERENCES_ID,),
            ).fetchone()
        if row is None:
            return None
        return self._row_to_record(row)

    def ensure_exists(self) -> PreferencesRecord:
        record = self.get()
        if record is not None:
            return record
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "INSERT OR IGNORE INTO sovereign_user_preferences "
                "(preferences_id, onboarding_completed, sidebar_collapsed, restore_last_route, "
                "last_route_id, motion_preference, revision, created_at, updated_at) "
                "VALUES (?, 0, 0, 1, 'home', 'system', 1, ?, ?)",
                (PREFERENCES_ID, now, now),
            )
        return self.get()  # type: ignore[return-value]

    def patch(
        self,
        expected_revision: int,
        onboarding_completed: bool | None = None,
        sidebar_collapsed: bool | None = None,
        restore_last_route: bool | None = None,
        last_route_id: str | None = ...,  # type: ignore[assignment]
        motion_preference: str | None = None,
    ) -> PreferencesRecord | None:
        """Patch preferences. Returns updated record or None on conflict."""
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_user_preferences WHERE preferences_id = ?",
                (PREFERENCES_ID,),
            ).fetchone()
            if row is None:
                return None
            if row["revision"] != expected_revision:
                return None

            # Build update from current values + patches
            new_onboarding = bool(onboarding_completed) if onboarding_completed is not None else bool(row["onboarding_completed"])
            new_sidebar = bool(sidebar_collapsed) if sidebar_collapsed is not None else bool(row["sidebar_collapsed"])
            new_restore = bool(restore_last_route) if restore_last_route is not None else bool(row["restore_last_route"])
            new_route = last_route_id if last_route_id is not ... else row["last_route_id"]  # type: ignore[misc]
            new_motion = motion_preference if motion_preference is not None else row["motion_preference"]
            new_rev = expected_revision + 1

            conn.execute(
                "UPDATE sovereign_user_preferences SET "
                "onboarding_completed=?, sidebar_collapsed=?, restore_last_route=?, "
                "last_route_id=?, motion_preference=?, revision=?, updated_at=? "
                "WHERE preferences_id=? AND revision=?",
                (int(new_onboarding), int(new_sidebar), int(new_restore),
                 new_route, new_motion, new_rev, now, PREFERENCES_ID, expected_revision),
            )
        return self.get()
