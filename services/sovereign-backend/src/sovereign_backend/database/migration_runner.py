"""
Migration runner — Step 29.
Transactional, lock-safe, history-recording migration executor.
Supports maintenance mode, concurrent protection, and rollback.
"""
from __future__ import annotations
import asyncio
import logging
import threading
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migration_history import MigrationHistoryManager
from sovereign_backend.database.migration_preflight import run_preflight
from sovereign_backend.database.migrations import LATEST_VERSION, MigrationError
from sovereign_backend.database.schema_fingerprint import compute_fingerprint_from_db
from sovereign_backend.database.schema_state import SchemaStateManager
from sovereign_backend.version import BACKEND_VERSION

__all__ = ["MigrationRunner", "MigrationRunnerError"]

logger = logging.getLogger(__name__)

# Process-level migration lock — prevents concurrent migration attempts
_MIGRATION_LOCK = threading.Lock()


class MigrationRunnerError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


class MigrationRunner:
    """Transactional migration executor with history and fingerprint support."""

    def __init__(
        self,
        db_path: Path,
        db_write_lock: asyncio.Lock,
        busy_timeout_ms: int = 5000,
    ) -> None:
        self._db_path = db_path
        self._db_write_lock = db_write_lock
        self._busy_timeout_ms = busy_timeout_ms
        self._history = MigrationHistoryManager(db_path, busy_timeout_ms)
        self._state = SchemaStateManager(db_path, busy_timeout_ms)

    async def apply_pending(
        self,
        auto_apply: bool = False,
        verified_backup_available: bool = False,
    ) -> int:
        """
        Apply all pending approved migrations.
        Returns count of applied migrations.
        Raises MigrationRunnerError on failure.
        """
        # Acquire process-level migration lock
        if not _MIGRATION_LOCK.acquire(blocking=False):
            raise MigrationRunnerError(
                "database_migration_in_progress",
                "Another migration is already in progress.",
            )
        try:
            return await self._apply_under_lock(auto_apply, verified_backup_available)
        finally:
            _MIGRATION_LOCK.release()

    async def _apply_under_lock(
        self,
        auto_apply: bool,
        verified_backup_available: bool,
    ) -> int:
        # Preflight checks (read-only)
        try:
            pending_versions = await asyncio.to_thread(
                run_preflight, self._db_path, self._busy_timeout_ms, verified_backup_available
            )
        except MigrationError as exc:
            raise MigrationRunnerError(exc.code, exc.safe_message) from exc

        if not pending_versions:
            return 0  # Already current

        if not auto_apply:
            raise MigrationRunnerError(
                "database_migration_required",
                f"Database needs migration to version {LATEST_VERSION}. Run: sovereign-backend database migrate",
            )

        # Acquire database write lock
        async with self._db_write_lock:
            return await asyncio.to_thread(
                self._apply_migrations_sync, pending_versions
            )

    def _apply_migrations_sync(self, pending_versions: list[int]) -> int:
        """Apply migrations synchronously within the write lock. Transactional."""
        known_by_version = {m.version: m for m in ALL_MIGRATIONS}
        from_version_pre = _get_max_applied_version(self._db_path, self._busy_timeout_ms)

        run_id = self._history.create_run(
            from_version=from_version_pre,
            target_version=LATEST_VERSION,
            planned_count=len(pending_versions),
            application_version=BACKEND_VERSION,
        )

        applied_count = 0
        try:
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute("BEGIN IMMEDIATE")
                try:
                    for version in sorted(pending_versions):
                        migration = known_by_version[version]
                        migration.apply(conn)
                        now = datetime.now(timezone.utc).isoformat()
                        conn.execute(
                            "INSERT INTO sovereign_schema_migrations "
                            "(version, name, checksum, applied_at, application_version) "
                            "VALUES (?, ?, ?, ?, ?)",
                            (migration.version, migration.name, migration.checksum, now, BACKEND_VERSION),
                        )
                        applied_count += 1
                    conn.execute("COMMIT")
                except Exception:
                    try:
                        conn.execute("ROLLBACK")
                    except Exception:
                        pass
                    raise

            # Post-apply: update schema state and fingerprint
            fp = compute_fingerprint_from_db(self._db_path, self._busy_timeout_ms) or "0" * 64
            self._state.upsert_state(
                current_schema_version=LATEST_VERSION,
                schema_fingerprint=fp,
                migration_status="current",
                last_successful_migration_version=LATEST_VERSION,
                last_migration_run_id=run_id,
            )
            self._history.mark_succeeded(run_id, applied_count)
            logger.info('{"event": "migrations_applied", "count": %d, "target_version": %d}',
                        applied_count, LATEST_VERSION)
            return applied_count

        except Exception as exc:
            self._history.mark_failed(run_id, type(exc).__name__, applied_count)
            self._state.upsert_state(
                current_schema_version=from_version_pre,
                schema_fingerprint="0" * 64,
                migration_status="migration-failed",
                last_successful_migration_version=from_version_pre,
                last_migration_run_id=run_id,
            )
            logger.error('{"event": "migration_failed", "error_type": "%s"}', type(exc).__name__)
            raise MigrationRunnerError(
                "database_migration_failed",
                "Migration failed and was rolled back.",
            ) from exc


def _get_max_applied_version(db_path: Path, busy_timeout_ms: int) -> int:
    try:
        with open_connection(db_path, busy_timeout_ms=busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT MAX(version) FROM sovereign_schema_migrations"
            ).fetchone()
        return row[0] if row and row[0] is not None else 0
    except Exception:
        return 0
