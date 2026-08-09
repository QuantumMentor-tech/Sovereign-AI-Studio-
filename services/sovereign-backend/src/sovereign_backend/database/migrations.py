"""
Migration engine — Step 29 (updated from Step 25).
Checksummed, ordered, atomic, rollback-safe.
Integrates schema state and fingerprint tracking.
"""
from __future__ import annotations
import logging
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.errors import (
    ERR_DATABASE_MIGRATION_REQUIRED,
    ERR_DATABASE_SCHEMA_TOO_NEW,
    ERR_DATABASE_MIGRATION_CHECKSUM_MISMATCH,
)
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.version import BACKEND_VERSION

if TYPE_CHECKING:
    from sovereign_backend.database.migration_definitions.v0001_initial import _MigrationDefinition

__all__ = ["MigrationEngine", "MigrationState", "MigrationError"]

logger = logging.getLogger(__name__)

LATEST_VERSION: int = max(m.version for m in ALL_MIGRATIONS)
MINIMUM_SUPPORTED_VERSION: int = 1


class MigrationError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


class MigrationState:
    def __init__(
        self,
        applied_versions: list[int],
        latest_version: int,
        pending_versions: list[int],
    ) -> None:
        self.applied_versions = applied_versions
        self.latest_version = latest_version
        self.pending_versions = pending_versions

    @property
    def is_current(self) -> bool:
        return not self.pending_versions

    @property
    def schema_version(self) -> int:
        return max(self.applied_versions) if self.applied_versions else 0


class MigrationEngine:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def _now_iso(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def _get_applied_versions(self, conn: sqlite3.Connection) -> list[int]:
        try:
            rows = conn.execute(
                "SELECT version FROM sovereign_schema_migrations ORDER BY version ASC"
            ).fetchall()
            return [r[0] for r in rows]
        except sqlite3.OperationalError:
            return []

    def _get_applied_checksum(self, conn: sqlite3.Connection, version: int) -> str | None:
        try:
            row = conn.execute(
                "SELECT checksum FROM sovereign_schema_migrations WHERE version = ?",
                (version,)
            ).fetchone()
            return row[0] if row else None
        except sqlite3.OperationalError:
            return None

    def _record_migration(self, conn: sqlite3.Connection, migration: "_MigrationDefinition") -> None:
        conn.execute(
            "INSERT INTO sovereign_schema_migrations (version, name, checksum, applied_at, application_version) "
            "VALUES (?, ?, ?, ?, ?)",
            (migration.version, migration.name, migration.checksum, self._now_iso(), BACKEND_VERSION),
        )

    def verify_existing_checksums(self, conn: sqlite3.Connection) -> None:
        applied = self._get_applied_versions(conn)
        known_by_version = {m.version: m for m in ALL_MIGRATIONS}
        for version in applied:
            if version not in known_by_version:
                if version > LATEST_VERSION:
                    raise MigrationError(
                        ERR_DATABASE_SCHEMA_TOO_NEW,
                        f"Database schema version {version} is newer than this application supports (latest: {LATEST_VERSION}).",
                    )
                continue
            migration = known_by_version[version]
            stored_checksum = self._get_applied_checksum(conn, version)
            if stored_checksum is not None and stored_checksum != migration.checksum:
                raise MigrationError(
                    ERR_DATABASE_MIGRATION_CHECKSUM_MISMATCH,
                    f"Migration v{version} checksum mismatch.",
                )

    def get_state(self) -> MigrationState:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            applied = self._get_applied_versions(conn)
        all_versions = sorted(m.version for m in ALL_MIGRATIONS)
        pending = [v for v in all_versions if v not in applied]
        return MigrationState(
            applied_versions=applied,
            latest_version=LATEST_VERSION,
            pending_versions=pending,
        )

    def bootstrap(self) -> None:
        """Fresh bootstrap: apply all migrations atomically."""
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                for migration in sorted(ALL_MIGRATIONS, key=lambda m: m.version):
                    migration.apply(conn)
                    self._record_migration(conn, migration)
                conn.execute("COMMIT")
            except Exception:
                try:
                    conn.execute("ROLLBACK")
                except Exception:
                    pass
                raise
        logger.info('{"event": "database_bootstrapped", "schema_version": %d}', LATEST_VERSION)

    def validate_and_migrate(self, auto_apply: bool) -> None:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            applied = self._get_applied_versions(conn)

        for version in applied:
            if version > LATEST_VERSION:
                raise MigrationError(
                    ERR_DATABASE_SCHEMA_TOO_NEW,
                    f"Database schema v{version} is newer than this application supports (latest: {LATEST_VERSION}).",
                )

        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            self.verify_existing_checksums(conn)

        all_versions = sorted(m.version for m in ALL_MIGRATIONS)
        pending = [v for v in all_versions if v not in applied]

        if not pending:
            logger.info('{"event": "database_schema_current", "schema_version": %d}', LATEST_VERSION)
            return

        if not auto_apply:
            raise MigrationError(
                ERR_DATABASE_MIGRATION_REQUIRED,
                f"Database needs migration to version {LATEST_VERSION}. Run: sovereign-backend database migrate",
            )

        self._apply_pending(pending)

    def _apply_pending(self, pending_versions: list[int]) -> None:
        """Apply pending migrations atomically."""
        by_version = {m.version: m for m in ALL_MIGRATIONS}
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                for version in sorted(pending_versions):
                    migration = by_version[version]
                    migration.apply(conn)
                    self._record_migration(conn, migration)
                conn.execute("COMMIT")
            except Exception:
                try:
                    conn.execute("ROLLBACK")
                except Exception:
                    pass
                raise
        logger.info('{"event": "migrations_applied", "count": %d}', len(pending_versions))


class MigrationError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


class MigrationState:
    def __init__(
        self,
        applied_versions: list[int],
        latest_version: int,
        pending_versions: list[int],
    ) -> None:
        self.applied_versions = applied_versions
        self.latest_version = latest_version
        self.pending_versions = pending_versions

    @property
    def is_current(self) -> bool:
        return not self.pending_versions

    @property
    def schema_version(self) -> int:
        return max(self.applied_versions) if self.applied_versions else 0


class MigrationEngine:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def _now_iso(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def _get_applied_versions(self, conn: sqlite3.Connection) -> list[int]:
        """Read applied migration versions. Returns [] if the table doesn't exist."""
        try:
            rows = conn.execute(
                "SELECT version FROM sovereign_schema_migrations ORDER BY version ASC"
            ).fetchall()
            return [r[0] for r in rows]
        except sqlite3.OperationalError:
            return []

    def _get_applied_checksum(self, conn: sqlite3.Connection, version: int) -> str | None:
        try:
            row = conn.execute(
                "SELECT checksum FROM sovereign_schema_migrations WHERE version = ?",
                (version,)
            ).fetchone()
            return row[0] if row else None
        except sqlite3.OperationalError:
            return None

    def _record_migration(self, conn: sqlite3.Connection, migration: "_MigrationDefinition") -> None:
        conn.execute(
            "INSERT INTO sovereign_schema_migrations (version, name, checksum, applied_at, application_version) "
            "VALUES (?, ?, ?, ?, ?)",
            (migration.version, migration.name, migration.checksum, self._now_iso(), BACKEND_VERSION),
        )

    def verify_existing_checksums(self, conn: sqlite3.Connection) -> None:
        """Verify checksums of all already-applied migrations. Raises MigrationError on mismatch."""
        applied = self._get_applied_versions(conn)
        known_by_version = {m.version: m for m in ALL_MIGRATIONS}
        for version in applied:
            if version not in known_by_version:
                # Applied migration that we don't know about — could be a future migration
                if version > LATEST_VERSION:
                    raise MigrationError(
                        ERR_DATABASE_SCHEMA_TOO_NEW,
                        f"Database schema version {version} is newer than this application supports (latest: {LATEST_VERSION}).",
                    )
                # Unknown past migration — skip (could be from a future step)
                continue
            migration = known_by_version[version]
            stored_checksum = self._get_applied_checksum(conn, version)
            if stored_checksum is not None and stored_checksum != migration.checksum:
                raise MigrationError(
                    ERR_DATABASE_MIGRATION_CHECKSUM_MISMATCH,
                    f"Migration v{version} checksum mismatch.",
                )

    def get_state(self) -> MigrationState:
        """Return current migration state without modifying the database."""
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            applied = self._get_applied_versions(conn)
        all_versions = sorted(m.version for m in ALL_MIGRATIONS)
        pending = [v for v in all_versions if v not in applied]
        return MigrationState(
            applied_versions=applied,
            latest_version=LATEST_VERSION,
            pending_versions=pending,
        )

    def bootstrap(self) -> None:
        """
        Fresh bootstrap: apply all migrations atomically.
        Only called when the database file does not yet exist.
        """
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                for migration in sorted(ALL_MIGRATIONS, key=lambda m: m.version):
                    migration.apply(conn)
                    self._record_migration(conn, migration)
                conn.execute("COMMIT")
            except Exception:
                try:
                    conn.execute("ROLLBACK")
                except Exception:
                    pass
                raise
        logger.info('{"event": "database_bootstrapped", "schema_version": %d}', LATEST_VERSION)

    def validate_and_migrate(self, auto_apply: bool) -> None:
        """
        Validate existing database and optionally apply pending migrations.
        Raises MigrationError for future schema, checksum mismatch.
        Raises MigrationError for migration-required when auto_apply=False.
        """
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            applied = self._get_applied_versions(conn)

        # Check for future schema
        for version in applied:
            if version > LATEST_VERSION:
                raise MigrationError(
                    ERR_DATABASE_SCHEMA_TOO_NEW,
                    f"Database schema v{version} is newer than this application supports (latest: {LATEST_VERSION}).",
                )

        # Verify existing checksums
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            self.verify_existing_checksums(conn)

        # Find pending migrations
        all_versions = sorted(m.version for m in ALL_MIGRATIONS)
        pending = [v for v in all_versions if v not in applied]

        if not pending:
            logger.info('{"event": "database_schema_current", "schema_version": %d}', LATEST_VERSION)
            return

        if not auto_apply:
            raise MigrationError(
                ERR_DATABASE_MIGRATION_REQUIRED,
                f"Database needs migration to version {LATEST_VERSION}. Run: sovereign-backend database migrate",
            )

        # Apply pending migrations
        self._apply_pending(pending)

    def _apply_pending(self, pending_versions: list[int]) -> None:
        """Apply pending migrations atomically."""
        by_version = {m.version: m for m in ALL_MIGRATIONS}
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                for version in sorted(pending_versions):
                    migration = by_version[version]
                    migration.apply(conn)
                    self._record_migration(conn, migration)
                conn.execute("COMMIT")
            except Exception:
                try:
                    conn.execute("ROLLBACK")
                except Exception:
                    pass
                raise
        logger.info('{"event": "migrations_applied", "count": %d}', len(pending_versions))
