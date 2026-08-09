"""
Database manager — Step 29 (updated from Step 25).
Owns lifecycle, schema state, fingerprint, and migration runner integration.
"""
from __future__ import annotations
import asyncio
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.errors import (
    ERR_DATABASE_INTEGRITY_FAILED,
    ERR_DATABASE_UNAVAILABLE,
    get_database_safe_message,
)
from sovereign_backend.database.migrations import MigrationEngine, MigrationError, LATEST_VERSION
from sovereign_backend.database.models import DatabaseStatus
from sovereign_backend.database.pragmas import apply_wal_mode
from sovereign_backend.database.schema_fingerprint import compute_fingerprint_from_db
from sovereign_backend.database.schema_state import SchemaStateManager

__all__ = ["DatabaseManager"]

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Backend-exclusive database lifecycle manager."""

    def __init__(self, config: DatabaseConfig) -> None:
        self._config = config
        self._write_lock = asyncio.Lock()
        self._status: DatabaseStatus = "not-configured"
        self._schema_version: int = 0
        self._journal_mode: str = "unknown"
        self._error_code: str | None = None
        self._migration_engine = MigrationEngine(
            config.db_path,
            busy_timeout_ms=config.busy_timeout_ms,
        )
        self._schema_state = SchemaStateManager(
            config.db_path,
            busy_timeout_ms=config.busy_timeout_ms,
        )

    @property
    def status(self) -> DatabaseStatus:
        return self._status

    @property
    def schema_version(self) -> int:
        return self._schema_version

    @property
    def journal_mode(self) -> str:
        return self._journal_mode

    @property
    def error_code(self) -> str | None:
        return self._error_code

    @property
    def latest_supported_version(self) -> int:
        return LATEST_VERSION

    async def initialize(self) -> None:
        """Initialize the database. Must be called from the async lifespan."""
        self._status = "initializing"

        try:
            # Ensure data directory exists
            self._config.data_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            self._status = "unavailable"
            self._error_code = ERR_DATABASE_UNAVAILABLE
            logger.error('{"event": "database_data_dir_failed", "error_type": "%s"}', type(exc).__name__)
            raise ValueError(ERR_DATABASE_UNAVAILABLE) from exc

        is_new = not self._config.db_path.exists()

        try:
            if is_new:
                await self._bootstrap_new()
            else:
                await self._validate_existing()
        except MigrationError as exc:
            self._status = "migration-required" if exc.code == "database_migration_required" else \
                          "schema-too-new" if exc.code == "database_schema_too_new" else \
                          "checksum-mismatch"
            self._error_code = exc.code
            logger.error('{"event": "database_init_failed", "error_code": "%s"}', exc.code)
            raise ValueError(exc.code) from exc
        except Exception as exc:
            self._status = "unavailable"
            self._error_code = ERR_DATABASE_UNAVAILABLE
            logger.error('{"event": "database_init_error", "error_type": "%s"}', type(exc).__name__)
            raise ValueError(ERR_DATABASE_UNAVAILABLE) from exc

        # Quick integrity check
        ok = await asyncio.to_thread(self._quick_check)
        if not ok:
            self._status = "integrity-failed"
            self._error_code = ERR_DATABASE_INTEGRITY_FAILED
            raise ValueError(ERR_DATABASE_INTEGRITY_FAILED)

        # Read final state
        await asyncio.to_thread(self._read_state)
        self._status = "ready"
        self._error_code = None
        logger.info('{"event": "database_ready", "schema_version": %d}', self._schema_version)

    async def _bootstrap_new(self) -> None:
        """Bootstrap fresh database with WAL, all migrations, and schema state."""
        await asyncio.to_thread(self._init_wal)
        async with self._write_lock:
            await asyncio.to_thread(self._migration_engine.bootstrap)
            await asyncio.to_thread(self._create_metadata)
            # Initialize schema state after bootstrap
            await asyncio.to_thread(self._init_schema_state)

    async def _validate_existing(self) -> None:
        """Validate and optionally migrate an existing database."""
        await asyncio.to_thread(
            self._migration_engine.validate_and_migrate,
            self._config.auto_apply_migrations,
        )
        # Refresh schema state after validation/migration
        await asyncio.to_thread(self._refresh_schema_state)

    def _init_wal(self) -> None:
        """Set WAL journal mode on the database."""
        with open_connection(self._config.db_path, busy_timeout_ms=self._config.busy_timeout_ms) as conn:
            mode = apply_wal_mode(conn)
            self._journal_mode = mode

    def _init_schema_state(self) -> None:
        """Initialize schema state after fresh bootstrap."""
        fp = compute_fingerprint_from_db(self._config.db_path, self._config.busy_timeout_ms) or "0" * 64
        self._schema_state.upsert_state(
            current_schema_version=LATEST_VERSION,
            schema_fingerprint=fp,
            migration_status="current",
            last_successful_migration_version=LATEST_VERSION,
        )

    def _refresh_schema_state(self) -> None:
        """Refresh schema state after migration or validation."""
        try:
            state = self._migration_engine.get_state()
            fp = compute_fingerprint_from_db(self._config.db_path, self._config.busy_timeout_ms) or "0" * 64
            migration_status = "current" if state.is_current else "migration-required"
            self._schema_state.upsert_state(
                current_schema_version=state.schema_version,
                schema_fingerprint=fp,
                migration_status=migration_status,
                last_successful_migration_version=state.schema_version,
            )
        except Exception:
            pass  # Schema state refresh failure must not crash startup

    def _create_metadata(self) -> None:
        """Insert initial metadata after fresh bootstrap."""
        now = datetime.now(timezone.utc).isoformat()
        db_id = str(uuid.uuid4())
        with open_connection(self._config.db_path, busy_timeout_ms=self._config.busy_timeout_ms) as conn:
            conn.execute("BEGIN")
            try:
                conn.execute(
                    "INSERT OR IGNORE INTO sovereign_database_metadata (key, value, updated_at) VALUES (?, ?, ?)",
                    ("database_id", db_id, now),
                )
                conn.execute(
                    "INSERT OR IGNORE INTO sovereign_database_metadata (key, value, updated_at) VALUES (?, ?, ?)",
                    ("created_at", now, now),
                )
                conn.execute(
                    "INSERT OR IGNORE INTO sovereign_database_metadata (key, value, updated_at) VALUES (?, ?, ?)",
                    ("schema_version", str(LATEST_VERSION), now),
                )
                conn.execute("COMMIT")
            except Exception:
                conn.execute("ROLLBACK")
                raise

    def _quick_check(self) -> bool:
        """Run PRAGMA quick_check. Returns True if result is 'ok'."""
        try:
            with open_connection(self._config.db_path, busy_timeout_ms=self._config.busy_timeout_ms) as conn:
                row = conn.execute("PRAGMA quick_check").fetchone()
                result = row[0] if row else "failed"
                return str(result).strip().lower() == "ok"
        except Exception:
            return False

    def full_integrity_check(self) -> str:
        """Run PRAGMA integrity_check. Returns 'ok' or a description of issues."""
        try:
            with open_connection(self._config.db_path, busy_timeout_ms=self._config.busy_timeout_ms) as conn:
                rows = conn.execute("PRAGMA integrity_check").fetchall()
                results = [r[0] for r in rows]
                return "ok" if results == ["ok"] else "; ".join(results[:5])
        except Exception as exc:
            return f"check_failed: {type(exc).__name__}"

    def _read_state(self) -> None:
        """Read current journal mode and schema version."""
        try:
            with open_connection(self._config.db_path, busy_timeout_ms=self._config.busy_timeout_ms) as conn:
                row = conn.execute("PRAGMA journal_mode").fetchone()
                self._journal_mode = row[0] if row else "unknown"
                state = self._migration_engine.get_state()
                self._schema_version = state.schema_version
        except Exception:
            pass

    def get_metadata(self, key: str) -> str | None:
        """Read a metadata value. Returns None if not found."""
        try:
            with open_connection(self._config.db_path, busy_timeout_ms=self._config.busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT value FROM sovereign_database_metadata WHERE key = ?", (key,)
                ).fetchone()
                return row[0] if row else None
        except Exception:
            return None

    async def execute_write(self, fn: Any) -> Any:
        """Execute a write operation under the serialization lock."""
        async with self._write_lock:
            return await asyncio.to_thread(fn)

    def get_migration_planner(self):
        """Return a read-only migration planner for this database."""
        from sovereign_backend.database.migration_planner import MigrationPlanner
        return MigrationPlanner(self._config.db_path, self._config.busy_timeout_ms)
