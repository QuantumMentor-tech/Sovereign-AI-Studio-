"""
Migration v0023: unified-tool-protocol-registry — Step 51.
Additive. Creates normalized tables for tool definitions, immutable tool
versions, enable states, registry validations, compatibility results,
tool invocations, and tool invocation events.
Never stores credentials or raw private inputs.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0023"]

VERSION = 23
NAME = "unified-tool-protocol-registry"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds unified tool protocol, static tool registry, version, validation, compatibility, and invocation tables for Step 51."
AFFECTED_COMPONENTS = ["database", "tools"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_tool_definitions (
    tool_id                 TEXT PRIMARY KEY,
    display_name            TEXT NOT NULL,
    description             TEXT NOT NULL,
    category                TEXT NOT NULL,
    current_version         TEXT NOT NULL,
    status                  TEXT NOT NULL,
    risk_level              TEXT NOT NULL,
    side_effect_class       TEXT NOT NULL,
    created_by              TEXT NOT NULL,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_tool_versions (
    tool_version_id         TEXT PRIMARY KEY,
    tool_id                 TEXT NOT NULL REFERENCES sovereign_tool_definitions(tool_id),
    version                 TEXT NOT NULL,
    protocol_version        TEXT NOT NULL,
    manifest_json           TEXT NOT NULL,
    manifest_checksum       TEXT NOT NULL,
    status                  TEXT NOT NULL,
    created_at              TEXT NOT NULL,
    superseded_at           TEXT,
    UNIQUE(tool_id, version)
);

CREATE TABLE IF NOT EXISTS sovereign_tool_enable_states (
    tool_id                 TEXT PRIMARY KEY REFERENCES sovereign_tool_definitions(tool_id),
    enabled                 INTEGER NOT NULL DEFAULT 0,
    revision                INTEGER NOT NULL DEFAULT 1,
    updated_by              TEXT NOT NULL DEFAULT 'system',
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_tool_registry_validations (
    validation_id           TEXT PRIMARY KEY,
    tool_id                 TEXT NOT NULL,
    version                 TEXT NOT NULL,
    valid                   INTEGER NOT NULL,
    checksum_matched        INTEGER NOT NULL,
    errors_json             TEXT NOT NULL DEFAULT '[]',
    validated_at            TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_tool_compatibility_results (
    compatibility_id        TEXT PRIMARY KEY,
    tool_id                 TEXT NOT NULL,
    version                 TEXT NOT NULL,
    status                  TEXT NOT NULL,
    reasons_json            TEXT NOT NULL DEFAULT '[]',
    evaluated_at            TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_tool_invocations (
    invocation_id           TEXT PRIMARY KEY,
    tool_id                 TEXT NOT NULL,
    tool_version            TEXT NOT NULL,
    execution_run_id        TEXT,
    execution_run_step_id   TEXT,
    authorization_grant_id  TEXT,
    state                   TEXT NOT NULL,
    input_digest            TEXT,
    output_size_bytes       INTEGER,
    started_at              TEXT,
    completed_at            TEXT,
    failure_code            TEXT,
    trace_id                TEXT,
    span_id                 TEXT,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_tool_invocation_events (
    event_id                TEXT PRIMARY KEY,
    invocation_id           TEXT NOT NULL REFERENCES sovereign_tool_invocations(invocation_id),
    tool_id                 TEXT NOT NULL,
    sequence                INTEGER NOT NULL,
    stage                   TEXT NOT NULL,
    progress_kind           TEXT NOT NULL,
    progress_value          REAL,
    safe_message            TEXT NOT NULL,
    occurred_at             TEXT NOT NULL,
    UNIQUE(invocation_id, sequence)
);

CREATE INDEX IF NOT EXISTS idx_tool_versions_tool ON sovereign_tool_versions(tool_id, version);
CREATE INDEX IF NOT EXISTS idx_tool_invocations_run ON sovereign_tool_invocations(execution_run_id, created_at);
CREATE INDEX IF NOT EXISTS idx_tool_events_inv ON sovereign_tool_invocation_events(invocation_id, sequence);
"""

CHECKSUM = hashlib.sha256(_SQL.encode("utf-8")).hexdigest()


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


MIGRATION_V0023 = _MigrationDefinition()
