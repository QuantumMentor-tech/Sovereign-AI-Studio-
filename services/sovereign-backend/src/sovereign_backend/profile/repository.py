"""
Profile repository — Step 26.
Uses Step 25 connection/transaction architecture. No raw SQL in routes.
"""
from __future__ import annotations
import logging
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.profile.models import PROFILE_ID, ProfileRecord

__all__ = ["ProfileRepository"]

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ProfileRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def get(self) -> ProfileRecord | None:
        """Return the singleton profile or None if it doesn't exist."""
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT profile_id, display_name, preferred_name, locale, time_zone, "
                "revision, created_at, updated_at "
                "FROM sovereign_user_profile WHERE profile_id = ?",
                (PROFILE_ID,),
            ).fetchone()
        if row is None:
            return None
        return ProfileRecord(
            profile_id=row["profile_id"],
            display_name=row["display_name"],
            preferred_name=row["preferred_name"],
            locale=row["locale"],
            time_zone=row["time_zone"],
            revision=row["revision"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def ensure_exists(self) -> ProfileRecord:
        """Return the profile, creating defaults if absent."""
        record = self.get()
        if record is not None:
            return record
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "INSERT OR IGNORE INTO sovereign_user_profile "
                "(profile_id, display_name, preferred_name, locale, time_zone, revision, created_at, updated_at) "
                "VALUES (?, NULL, NULL, 'en', 'UTC', 1, ?, ?)",
                (PROFILE_ID, now, now),
            )
        return self.get()  # type: ignore[return-value]

    def update(
        self,
        display_name: str | None,
        preferred_name: str | None,
        locale: str,
        time_zone: str,
        expected_revision: int,
    ) -> ProfileRecord | None:
        """
        Update profile fields. Returns updated record, or None on revision conflict.
        Uses optimistic concurrency — increments revision on success.
        """
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            # Check current revision
            row = conn.execute(
                "SELECT revision FROM sovereign_user_profile WHERE profile_id = ?",
                (PROFILE_ID,),
            ).fetchone()
            if row is None:
                return None
            if row["revision"] != expected_revision:
                return None  # Caller detects conflict via None return

            new_rev = expected_revision + 1
            conn.execute(
                "UPDATE sovereign_user_profile SET "
                "display_name=?, preferred_name=?, locale=?, time_zone=?, "
                "revision=?, updated_at=? WHERE profile_id=? AND revision=?",
                (display_name, preferred_name, locale, time_zone, new_rev, now, PROFILE_ID, expected_revision),
            )
        return self.get()
