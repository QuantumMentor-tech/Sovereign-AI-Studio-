"""
Migration v0005: migration-governance — Step 29.
Additive. Creates schema_state and migration_runs tables.
requires_backup: false (additive only — no user data touched).
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0005"]

VERSION = 5
NAME = "migration-governance"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds schema-state singleton and migration-run history tables for release-safe governance."
AFFECTED_COMPONENTS = ["database"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_schema_state (
    state_id                       TEXT PRIMARY KEY,
    current_schema_version         INTEGER NOT NULL,
    schema_fingerprint             TEXT NOT NULL,
    migration_status               TEXT NOT NULL DEFAULT 'current',
    last_successful_migration_version INTEGER NOT NULL DEFAULT 0,
    last_migration_run_id          TEXT,
    created_at                     TEXT NOT NULL,
    updated_at                     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_migration_runs (
    run_id                  TEXT PRIMARY KEY,
    from_version            INTEGER NOT NULL,
    target_version          INTEGER NOT NULL,
    status                  TEXT NOT NULL DEFAULT 'planned',
    planned_migration_count INTEGER NOT NULL DEFAULT 0,
    applied_migration_count INTEGER NOT NULL DEFAULT 0,
    started_at              TEXT NOT NULL,
    completed_at            TEXT,
    failure_code            TEXT,
    application_version     TEXT NOT NULL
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


MIGRATION_V0005 = _MigrationDefinition()
