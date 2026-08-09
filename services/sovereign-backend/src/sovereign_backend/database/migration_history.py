"""
Migration run history — Step 29.
Records migration execution outcomes. No raw SQL, no paths, no secrets.
"""
from __future__ import annotations
import uuid
import logging
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.database.connection import open_connection

__all__ = ["MigrationHistoryManager"]

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class MigrationHistoryManager:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def _table_exists(self) -> bool:
        try:
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='sovereign_migration_runs'"
                ).fetchone()
            return row is not None
        except Exception:
            return False

    def create_run(
        self,
        from_version: int,
        target_version: int,
        planned_count: int,
        application_version: str,
    ) -> str:
        """Create a migration run record with status=running. Returns run_id."""
        if not self._table_exists():
            return str(uuid.uuid4())
        run_id = str(uuid.uuid4())
        now = _now()
        try:
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute(
                    "INSERT INTO sovereign_migration_runs "
                    "(run_id, from_version, target_version, status, planned_migration_count, "
                    "applied_migration_count, started_at, application_version) "
                    "VALUES (?, ?, ?, 'running', ?, 0, ?, ?)",
                    (run_id, from_version, target_version, planned_count, now, application_version),
                )
        except Exception as exc:
            logger.warning('{"event": "migration_run_create_failed", "error": "%s"}', type(exc).__name__)
        return run_id

    def mark_succeeded(self, run_id: str, applied_count: int) -> None:
        if not self._table_exists():
            return
        now = _now()
        try:
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute(
                    "UPDATE sovereign_migration_runs SET status='succeeded', applied_migration_count=?, completed_at=? "
                    "WHERE run_id=?",
                    (applied_count, now, run_id),
                )
        except Exception as exc:
            logger.warning('{"event": "migration_run_update_failed", "error": "%s"}', type(exc).__name__)

    def mark_failed(self, run_id: str, failure_code: str, applied_count: int) -> None:
        if not self._table_exists():
            return
        now = _now()
        # Truncate failure code — no raw SQL or paths
        safe_code = str(failure_code)[:64]
        try:
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute(
                    "UPDATE sovereign_migration_runs SET status='failed', failure_code=?, "
                    "applied_migration_count=?, completed_at=? WHERE run_id=?",
                    (safe_code, applied_count, now, run_id),
                )
        except Exception as exc:
            logger.warning('{"event": "migration_run_fail_update_failed", "error": "%s"}', type(exc).__name__)

    def get_recent_runs(self, limit: int = 10) -> list[dict]:
        if not self._table_exists():
            return []
        try:
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                rows = conn.execute(
                    "SELECT * FROM sovereign_migration_runs ORDER BY started_at DESC LIMIT ?",
                    (limit,),
                ).fetchall()
            return [dict(r) for r in rows]
        except Exception:
            return []
