"""
Migration v0013: unified-llm-provider-abstraction — Step 38.
Additive. Creates sovereign_external_providers and sovereign_provider_usage_records.
Never stores plaintext credentials, prompts, or generated responses.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0013"]

VERSION = 13
NAME = "unified-llm-provider-abstraction"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds unified external LLM provider state and sanitized usage tables for Step 38."
AFFECTED_COMPONENTS = ["database", "providers"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_external_providers (
    provider_id            TEXT PRIMARY KEY,
    display_name           TEXT NOT NULL,
    enabled                INTEGER NOT NULL DEFAULT 0,
    availability_state     TEXT NOT NULL DEFAULT 'not-configured',
    api_surface_version    TEXT,
    last_probe_at          TEXT,
    last_probe_error_code  TEXT,
    revision               INTEGER NOT NULL DEFAULT 1,
    created_at             TEXT NOT NULL,
    updated_at             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_provider_usage_records (
    usage_id               TEXT PRIMARY KEY,
    provider_id            TEXT NOT NULL,
    provider_model_id      TEXT NOT NULL,
    request_id             TEXT NOT NULL,
    input_tokens           INTEGER,
    output_tokens          INTEGER,
    cached_input_tokens    INTEGER,
    total_tokens           INTEGER,
    provider_reported      INTEGER NOT NULL DEFAULT 0,
    status                 TEXT NOT NULL,
    error_category         TEXT,
    duration_ms            INTEGER,
    created_at             TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_provider_usage_provider
    ON sovereign_provider_usage_records(provider_id, created_at);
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


MIGRATION_V0013 = _MigrationDefinition()
