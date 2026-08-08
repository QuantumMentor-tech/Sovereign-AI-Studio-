"""
Migration v0003: projects-and-workspaces — Step 27.
Creates sovereign_projects, sovereign_workspaces, sovereign_workspace_selection.
Includes indexes. No filesystem, no Git, no deletion.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0003"]

VERSION = 3
NAME = "projects-and-workspaces"

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_projects (
    project_id   TEXT PRIMARY KEY,
    name         TEXT NOT NULL,
    description  TEXT,
    status       TEXT NOT NULL DEFAULT 'active',
    revision     INTEGER NOT NULL DEFAULT 1,
    created_at   TEXT NOT NULL,
    updated_at   TEXT NOT NULL,
    archived_at  TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_workspaces (
    workspace_id   TEXT PRIMARY KEY,
    project_id     TEXT NOT NULL,
    name           TEXT NOT NULL,
    description    TEXT,
    workspace_type TEXT NOT NULL DEFAULT 'general',
    status         TEXT NOT NULL DEFAULT 'active',
    revision       INTEGER NOT NULL DEFAULT 1,
    created_at     TEXT NOT NULL,
    updated_at     TEXT NOT NULL,
    archived_at    TEXT,
    FOREIGN KEY(project_id) REFERENCES sovereign_projects(project_id)
);

CREATE TABLE IF NOT EXISTS sovereign_workspace_selection (
    selection_id        TEXT PRIMARY KEY,
    active_project_id   TEXT,
    active_workspace_id TEXT,
    revision            INTEGER NOT NULL DEFAULT 1,
    updated_at          TEXT NOT NULL
);

-- Indexes for project queries
CREATE INDEX IF NOT EXISTS idx_projects_status
    ON sovereign_projects(status);
CREATE INDEX IF NOT EXISTS idx_projects_updated_at
    ON sovereign_projects(updated_at DESC);

-- Indexes for workspace queries
CREATE INDEX IF NOT EXISTS idx_workspaces_project_id
    ON sovereign_workspaces(project_id);
CREATE INDEX IF NOT EXISTS idx_workspaces_status
    ON sovereign_workspaces(status);
CREATE INDEX IF NOT EXISTS idx_workspaces_updated_at
    ON sovereign_workspaces(updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_workspaces_project_name
    ON sovereign_workspaces(project_id, lower(name));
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
    apply = staticmethod(apply)  # type: ignore[assignment]

    def __repr__(self) -> str:
        return f"<Migration v{self.version}: {self.name}>"


MIGRATION_V0003 = _MigrationDefinition()
