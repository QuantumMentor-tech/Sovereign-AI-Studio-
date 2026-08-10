"""
Recovery history recorder — Step 30.
Records backup and restore operations in the database.
No paths stored. No raw SQL in responses.
"""
from __future__ import annotations
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction

__all__ = ["RecoveryHistoryManager"]

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class RecoveryHistoryManager:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def _table_exists(self, table: str) -> bool:
        try:
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,)
                ).fetchone()
            return row is not None
        except Exception:
            return False

    # ── Backup history ──────────────────────────────────────────────────────

    def record_backup_start(
        self,
        backup_id: str,
        database_schema_version: int,
    ) -> None:
        if not self._table_exists("sovereign_backup_history"):
            return
        try:
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute(
                    "INSERT OR IGNORE INTO sovereign_backup_history "
                    "(backup_id, backup_kind, format_version, database_schema_version, "
                    "status, created_at) VALUES (?, 'full-database', '1.0', ?, 'in-progress', ?)",
                    (backup_id, database_schema_version, _now()),
                )
        except Exception as exc:
            logger.warning('{"event": "backup_history_write_failed", "error": "%s"}', type(exc).__name__)

    def record_backup_complete(
        self,
        backup_id: str,
        size_bytes: int,
        checksum_short: str,
    ) -> None:
        if not self._table_exists("sovereign_backup_history"):
            return
        try:
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute(
                    "UPDATE sovereign_backup_history SET status='completed', "
                    "size_bytes=?, checksum_short=?, completed_at=? WHERE backup_id=?",
                    (size_bytes, checksum_short, _now(), backup_id),
                )
        except Exception as exc:
            logger.warning('{"event": "backup_history_update_failed", "error": "%s"}', type(exc).__name__)

    def record_backup_failed(self, backup_id: str, failure_code: str) -> None:
        if not self._table_exists("sovereign_backup_history"):
            return
        safe_code = str(failure_code)[:64]
        try:
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute(
                    "UPDATE sovereign_backup_history SET status='failed', "
                    "failure_code=?, completed_at=? WHERE backup_id=?",
                    (safe_code, _now(), backup_id),
                )
        except Exception as exc:
            logger.warning('{"event": "backup_history_fail_update_failed", "error": "%s"}', type(exc).__name__)

    def get_backup_history(self, limit: int = 20) -> list[dict]:
        if not self._table_exists("sovereign_backup_history"):
            return []
        try:
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                rows = conn.execute(
                    "SELECT * FROM sovereign_backup_history ORDER BY created_at DESC LIMIT ?",
                    (limit,),
                ).fetchall()
            return [dict(r) for r in rows]
        except Exception:
            return []

    # ── Recovery operations ─────────────────────────────────────────────────

    def record_recovery_start(
        self,
        operation_id: str,
        operation_type: str,
        source_format_version: str | None,
        source_schema_version: int | None,
    ) -> None:
        if not self._table_exists("sovereign_recovery_operations"):
            return
        try:
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute(
                    "INSERT OR IGNORE INTO sovereign_recovery_operations "
                    "(operation_id, operation_type, status, source_format_version, "
                    "source_schema_version, created_at, rolled_back) VALUES (?, ?, 'in-progress', ?, ?, ?, 0)",
                    (operation_id, operation_type, source_format_version,
                     source_schema_version, _now()),
                )
        except Exception as exc:
            logger.warning('{"event": "recovery_history_write_failed", "error": "%s"}', type(exc).__name__)

    def record_recovery_complete(self, operation_id: str) -> None:
        if not self._table_exists("sovereign_recovery_operations"):
            return
        try:
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute(
                    "UPDATE sovereign_recovery_operations SET status='completed', "
                    "completed_at=? WHERE operation_id=?",
                    (_now(), operation_id),
                )
        except Exception as exc:
            logger.warning('{"event": "recovery_complete_update_failed", "error": "%s"}', type(exc).__name__)

    def record_recovery_failed(
        self, operation_id: str, failure_code: str, rolled_back: bool = False
    ) -> None:
        if not self._table_exists("sovereign_recovery_operations"):
            return
        safe_code = str(failure_code)[:64]
        status = "rolled-back" if rolled_back else "failed"
        try:
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute(
                    "UPDATE sovereign_recovery_operations SET status=?, failure_code=?, "
                    "rolled_back=?, completed_at=? WHERE operation_id=?",
                    (status, safe_code, 1 if rolled_back else 0, _now(), operation_id),
                )
        except Exception as exc:
            logger.warning('{"event": "recovery_fail_update_failed", "error": "%s"}', type(exc).__name__)

    def get_recovery_history(self, limit: int = 20) -> list[dict]:
        if not self._table_exists("sovereign_recovery_operations"):
            return []
        try:
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                rows = conn.execute(
                    "SELECT * FROM sovereign_recovery_operations ORDER BY created_at DESC LIMIT ?",
                    (limit,),
                ).fetchall()
            return [dict(r) for r in rows]
        except Exception:
            return []
