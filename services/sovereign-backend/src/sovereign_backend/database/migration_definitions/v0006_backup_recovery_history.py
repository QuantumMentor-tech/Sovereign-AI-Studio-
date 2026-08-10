"""
Migration v0006: backup-and-recovery-history — Step 30.
Additive. Creates backup_history and recovery_operations tables.
requires_backup: false (additive only — no user data touched).
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0006"]

VERSION = 6
NAME = "backup-and-recovery-history"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds backup history and recovery operations tables for Step 30 backup/restore governance."
AFFECTED_COMPONENTS = ["database", "backup"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_backup_history (
    backup_id               TEXT PRIMARY KEY,
    backup_kind             TEXT NOT NULL DEFAULT 'full-database',
    format_version          TEXT NOT NULL DEFAULT '1.0',
    database_schema_version INTEGER NOT NULL DEFAULT 0,
    status                  TEXT NOT NULL DEFAULT 'completed',
    size_bytes              INTEGER,
    checksum_short          TEXT,
    created_at              TEXT NOT NULL,
    completed_at            TEXT,
    failure_code            TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_recovery_operations (
    operation_id            TEXT PRIMARY KEY,
    operation_type          TEXT NOT NULL,
    status                  TEXT NOT NULL DEFAULT 'completed',
    source_format_version   TEXT,
    source_schema_version   INTEGER,
    created_at              TEXT NOT NULL,
    completed_at            TEXT,
    failure_code            TEXT,
    rolled_back             INTEGER NOT NULL DEFAULT 0
);
"""


def _checksum(sql: str) -> str:
    return hashlib.sha256(sql.strip().encode("utf-8")).hexdigest()


CHECKSUM: str = _checksum(_SQL)


def apply(conn: sqlite3.Connection) -> None:
    """Apply migration. Called within an open transaction."""
    conn.executescript(_SQL)


class _MigrationDefinition:
    version: int = VERSION
    name: str = NAME
    checksum: str = CHECKSUM
    risk_classification: str = RISK_CLASSIFICATION
    requires_backup: bool = REQUIRES_BACKUP
    minimum_application_version: str = MINIMUM_APPLICATION_VERSION
    summary: str = SUMMARY
    affected_components: list[str] = AFFECTED_COMPONENTS
    apply = staticmethod(apply)  # type: ignore[assignment]

    def __repr__(self) -> str:
        return f"<Migration v{self.version}: {self.name} [{self.risk_classification}]>"


MIGRATION_V0006 = _MigrationDefinition()
