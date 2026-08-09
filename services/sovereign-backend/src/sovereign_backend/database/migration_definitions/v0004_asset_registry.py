"""
Migration v0004: model-dataset-artifact-registry — Step 28.
Creates sovereign_models, sovereign_datasets, sovereign_artifacts.
No file execution, no content parsing, no deletion.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0004"]

VERSION = 4
NAME = "model-dataset-artifact-registry"

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_models (
    model_id         TEXT PRIMARY KEY,
    project_id       TEXT NOT NULL,
    workspace_id     TEXT,
    name             TEXT NOT NULL,
    description      TEXT,
    model_family     TEXT,
    model_format     TEXT NOT NULL,
    parameter_count  INTEGER,
    quantization     TEXT,
    source_mode      TEXT NOT NULL DEFAULT 'metadata-only',
    source_path      TEXT,
    source_name      TEXT,
    size_bytes       INTEGER,
    availability_state TEXT NOT NULL DEFAULT 'unknown',
    status           TEXT NOT NULL DEFAULT 'active',
    revision         INTEGER NOT NULL DEFAULT 1,
    created_at       TEXT NOT NULL,
    updated_at       TEXT NOT NULL,
    archived_at      TEXT,
    FOREIGN KEY(project_id) REFERENCES sovereign_projects(project_id)
);

CREATE TABLE IF NOT EXISTS sovereign_datasets (
    dataset_id       TEXT PRIMARY KEY,
    project_id       TEXT NOT NULL,
    workspace_id     TEXT,
    name             TEXT NOT NULL,
    description      TEXT,
    dataset_format   TEXT NOT NULL,
    license_label    TEXT,
    record_count     INTEGER,
    source_mode      TEXT NOT NULL DEFAULT 'metadata-only',
    source_path      TEXT,
    source_name      TEXT,
    size_bytes       INTEGER,
    availability_state TEXT NOT NULL DEFAULT 'unknown',
    status           TEXT NOT NULL DEFAULT 'active',
    revision         INTEGER NOT NULL DEFAULT 1,
    created_at       TEXT NOT NULL,
    updated_at       TEXT NOT NULL,
    archived_at      TEXT,
    FOREIGN KEY(project_id) REFERENCES sovereign_projects(project_id)
);

CREATE TABLE IF NOT EXISTS sovereign_artifacts (
    artifact_id      TEXT PRIMARY KEY,
    project_id       TEXT NOT NULL,
    workspace_id     TEXT,
    name             TEXT NOT NULL,
    description      TEXT,
    artifact_type    TEXT NOT NULL,
    media_type       TEXT,
    source_mode      TEXT NOT NULL DEFAULT 'metadata-only',
    source_path      TEXT,
    source_name      TEXT,
    size_bytes       INTEGER,
    availability_state TEXT NOT NULL DEFAULT 'unknown',
    status           TEXT NOT NULL DEFAULT 'active',
    revision         INTEGER NOT NULL DEFAULT 1,
    created_at       TEXT NOT NULL,
    updated_at       TEXT NOT NULL,
    archived_at      TEXT,
    FOREIGN KEY(project_id) REFERENCES sovereign_projects(project_id)
);

CREATE INDEX IF NOT EXISTS idx_models_project_id ON sovereign_models(project_id);
CREATE INDEX IF NOT EXISTS idx_models_status ON sovereign_models(status);
CREATE INDEX IF NOT EXISTS idx_models_updated_at ON sovereign_models(updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_datasets_project_id ON sovereign_datasets(project_id);
CREATE INDEX IF NOT EXISTS idx_datasets_status ON sovereign_datasets(status);
CREATE INDEX IF NOT EXISTS idx_datasets_updated_at ON sovereign_datasets(updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_artifacts_project_id ON sovereign_artifacts(project_id);
CREATE INDEX IF NOT EXISTS idx_artifacts_status ON sovereign_artifacts(status);
CREATE INDEX IF NOT EXISTS idx_artifacts_updated_at ON sovereign_artifacts(updated_at DESC);
"""


def _checksum(sql: str) -> str:
    return hashlib.sha256(sql.strip().encode("utf-8")).hexdigest()


CHECKSUM: str = _checksum(_SQL)


def apply(conn: sqlite3.Connection) -> None:
    conn.executescript(_SQL)


class _MigrationDefinition:
    version: int = VERSION
    name: str = NAME
    checksum: str = CHECKSUM
    apply = staticmethod(apply)  # type: ignore[assignment]

    def __repr__(self) -> str:
        return f"<Migration v{self.version}: {self.name}>"


MIGRATION_V0004 = _MigrationDefinition()
