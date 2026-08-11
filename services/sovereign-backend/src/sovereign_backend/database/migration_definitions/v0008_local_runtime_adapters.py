"""
Migration v0008: local-runtime-adapters — Step 33.
Additive. Creates runtime adapter and model-runtime binding tables.
requires_backup: false (additive only).
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0008"]

VERSION = 8
NAME = "local-runtime-adapters"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds runtime adapter state and model-runtime binding tables for Step 33."
AFFECTED_COMPONENTS = ["database", "runtime"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_runtime_adapters (
    adapter_id              TEXT PRIMARY KEY,
    display_name            TEXT NOT NULL,
    adapter_version         TEXT NOT NULL,
    availability_state      TEXT NOT NULL DEFAULT 'unknown',
    runtime_version         TEXT,
    last_probe_at           TEXT,
    last_probe_error_code   TEXT,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_model_runtime_bindings (
    binding_id                  TEXT PRIMARY KEY,
    model_id                    TEXT NOT NULL,
    adapter_id                  TEXT NOT NULL,
    compatibility_state         TEXT NOT NULL DEFAULT 'unknown',
    compatibility_warnings_json TEXT NOT NULL DEFAULT '[]',
    preferred_compute_hint      TEXT,
    revision                    INTEGER NOT NULL DEFAULT 1,
    created_at                  TEXT NOT NULL,
    updated_at                  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_runtime_bindings_model
    ON sovereign_model_runtime_bindings(model_id);

CREATE INDEX IF NOT EXISTS idx_runtime_bindings_adapter
    ON sovereign_model_runtime_bindings(adapter_id);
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


MIGRATION_V0008 = _MigrationDefinition()
