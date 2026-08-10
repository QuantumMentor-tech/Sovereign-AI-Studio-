"""
Migration v0007: local-model-discovery — Step 32.
Additive. Creates discovery runs, candidates, sources, and metadata tables.
requires_backup: false (additive only — no user data touched).
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0007"]

VERSION = 7
NAME = "local-model-discovery"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds local model discovery tables: runs, candidates, sources, metadata."
AFFECTED_COMPONENTS = ["database", "model_discovery"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_model_discovery_runs (
    discovery_run_id    TEXT PRIMARY KEY,
    project_id          TEXT NOT NULL,
    workspace_id        TEXT,
    source_kind         TEXT NOT NULL,
    source_root_private TEXT NOT NULL,
    status              TEXT NOT NULL DEFAULT 'queued',
    visited_entry_count INTEGER NOT NULL DEFAULT 0,
    candidate_count     INTEGER NOT NULL DEFAULT 0,
    warning_count       INTEGER NOT NULL DEFAULT 0,
    started_at          TEXT NOT NULL,
    completed_at        TEXT,
    created_by_job_id   TEXT,
    failure_code        TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_model_discovery_candidates (
    candidate_id            TEXT PRIMARY KEY,
    discovery_run_id        TEXT NOT NULL,
    package_kind            TEXT NOT NULL,
    source_kind             TEXT NOT NULL,
    source_path_private     TEXT NOT NULL,
    safe_name               TEXT NOT NULL,
    format_label            TEXT,
    architecture_hint       TEXT,
    quantization_hint       TEXT,
    context_length          INTEGER,
    parameter_count         INTEGER,
    size_bytes              INTEGER,
    shard_count             INTEGER,
    runtime_compatibility   TEXT,
    metadata_confidence     TEXT NOT NULL DEFAULT 'unknown',
    candidate_state         TEXT NOT NULL DEFAULT 'detected',
    registered_model_id     TEXT,
    warning_codes_json      TEXT,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL,
    FOREIGN KEY (discovery_run_id) REFERENCES sovereign_model_discovery_runs(discovery_run_id)
);

CREATE TABLE IF NOT EXISTS sovereign_model_sources (
    model_source_id     TEXT PRIMARY KEY,
    model_id            TEXT NOT NULL,
    source_kind         TEXT NOT NULL,
    source_path_private TEXT NOT NULL,
    safe_name           TEXT NOT NULL,
    package_kind        TEXT NOT NULL,
    availability_state  TEXT NOT NULL DEFAULT 'available',
    size_bytes          INTEGER,
    shard_count         INTEGER,
    revision            INTEGER NOT NULL DEFAULT 1,
    created_at          TEXT NOT NULL,
    updated_at          TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_model_metadata (
    model_id                TEXT PRIMARY KEY,
    architecture_hint       TEXT,
    model_family_hint       TEXT,
    quantization_hint       TEXT,
    context_length          INTEGER,
    parameter_count         INTEGER,
    tensor_count            INTEGER,
    tokenizer_type          TEXT,
    runtime_compatibility_json TEXT NOT NULL DEFAULT '[]',
    metadata_confidence     TEXT NOT NULL DEFAULT 'unknown',
    metadata_revision       INTEGER NOT NULL DEFAULT 1,
    updated_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_discovery_candidates_run
    ON sovereign_model_discovery_candidates(discovery_run_id);

CREATE INDEX IF NOT EXISTS idx_model_sources_model
    ON sovereign_model_sources(model_id);

CREATE INDEX IF NOT EXISTS idx_discovery_runs_project
    ON sovereign_model_discovery_runs(project_id);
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


MIGRATION_V0007 = _MigrationDefinition()
