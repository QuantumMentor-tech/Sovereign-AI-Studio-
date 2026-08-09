"""
Schema state management — Step 29.
Maintains the sovereign_schema_state singleton.
The applied migration records remain authoritative; this tracks summary state.
"""
from __future__ import annotations
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction

__all__ = ["SchemaStateManager", "SCHEMA_STATE_ID", "MigrationStatusValue"]

SCHEMA_STATE_ID = "local-schema"
MigrationStatusValue = Literal[
    "current", "migration-required", "migration-in-progress",
    "migration-failed", "incompatible", "checksum-mismatch",
]

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SchemaStateManager:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def _table_exists(self) -> bool:
        try:
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='sovereign_schema_state'"
                ).fetchone()
            return row is not None
        except Exception:
            return False

    def get_state(self) -> dict | None:
        """Return current schema state record or None if table doesn't exist."""
        if not self._table_exists():
            return None
        try:
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT * FROM sovereign_schema_state WHERE state_id=?", (SCHEMA_STATE_ID,)
                ).fetchone()
            if row is None:
                return None
            return dict(row)
        except Exception:
            return None

    def upsert_state(
        self,
        current_schema_version: int,
        schema_fingerprint: str,
        migration_status: str,
        last_successful_migration_version: int,
        last_migration_run_id: str | None = None,
    ) -> None:
        """Create or update the schema state singleton."""
        if not self._table_exists():
            return  # Table not yet created — skip
        now = _now()
        existing = self.get_state()
        if existing is None:
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute(
                    "INSERT INTO sovereign_schema_state "
                    "(state_id, current_schema_version, schema_fingerprint, migration_status, "
                    "last_successful_migration_version, last_migration_run_id, created_at, updated_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (SCHEMA_STATE_ID, current_schema_version, schema_fingerprint,
                     migration_status, last_successful_migration_version,
                     last_migration_run_id, now, now),
                )
        else:
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute(
                    "UPDATE sovereign_schema_state SET "
                    "current_schema_version=?, schema_fingerprint=?, migration_status=?, "
                    "last_successful_migration_version=?, last_migration_run_id=?, updated_at=? "
                    "WHERE state_id=?",
                    (current_schema_version, schema_fingerprint, migration_status,
                     last_successful_migration_version, last_migration_run_id, now, SCHEMA_STATE_ID),
                )
