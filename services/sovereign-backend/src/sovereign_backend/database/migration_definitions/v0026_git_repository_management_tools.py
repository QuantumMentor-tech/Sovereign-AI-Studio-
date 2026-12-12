"""
Migration v0026: git-repository-management-tools — Step 54.
Additive. Creates normalized tables for local Git repositories, validations,
change snapshots, operation proposals, executed operations, logical locks,
recovery records, and policy versions.
Never stores remote credentials or SSH keys.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0026"]

VERSION = 26
NAME = "git-repository-management-tools"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds local Git repository management, proposal, operation, locking, and recovery tables for Step 54."
AFFECTED_COMPONENTS = ["database", "git_tools"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_git_repositories (
    repository_id           TEXT PRIMARY KEY,
    workspace_root_id       TEXT NOT NULL,
    project_id              TEXT NOT NULL,
    workspace_id            TEXT,
    safe_name               TEXT NOT NULL,
    relative_repository_root TEXT NOT NULL,
    repository_state        TEXT NOT NULL,
    current_branch          TEXT,
    head_commit             TEXT,
    git_version             TEXT,
    policy_version          TEXT NOT NULL,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL,
    last_validated_at       TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_git_repository_validations (
    validation_id           TEXT PRIMARY KEY,
    repository_id           TEXT NOT NULL REFERENCES sovereign_git_repositories(repository_id),
    valid                   INTEGER NOT NULL,
    state                   TEXT NOT NULL,
    reasons_json            TEXT NOT NULL DEFAULT '[]',
    validated_at            TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_git_change_snapshots (
    snapshot_id             TEXT PRIMARY KEY,
    repository_id           TEXT NOT NULL REFERENCES sovereign_git_repositories(repository_id),
    head_commit             TEXT,
    current_branch          TEXT,
    status_digest           TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_git_operation_proposals (
    proposal_id             TEXT PRIMARY KEY,
    repository_id           TEXT NOT NULL REFERENCES sovereign_git_repositories(repository_id),
    operation_kind          TEXT NOT NULL,
    state                   TEXT NOT NULL,
    safe_summary            TEXT NOT NULL,
    expected_head           TEXT,
    expected_branch         TEXT,
    expected_repo_revision  INTEGER NOT NULL DEFAULT 1,
    payload_json            TEXT NOT NULL DEFAULT '{}',
    preview_json            TEXT NOT NULL DEFAULT '{}',
    risk_level              TEXT NOT NULL,
    required_permissions_json TEXT NOT NULL DEFAULT '[]',
    expires_at              TEXT NOT NULL,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_git_operations (
    operation_id            TEXT PRIMARY KEY,
    proposal_id             TEXT NOT NULL REFERENCES sovereign_git_operation_proposals(proposal_id),
    repository_id           TEXT NOT NULL REFERENCES sovereign_git_repositories(repository_id),
    operation_kind          TEXT NOT NULL,
    state                   TEXT NOT NULL,
    authorization_grant_id  TEXT NOT NULL,
    pre_head                TEXT,
    post_head               TEXT,
    failure_code            TEXT,
    recovery_guidance       TEXT,
    started_at              TEXT NOT NULL,
    completed_at            TEXT,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_git_operation_locks (
    repository_id           TEXT PRIMARY KEY REFERENCES sovereign_git_repositories(repository_id),
    owner_operation_id      TEXT NOT NULL,
    acquired_at             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_git_recovery_records (
    recovery_id             TEXT PRIMARY KEY,
    repository_id           TEXT NOT NULL REFERENCES sovereign_git_repositories(repository_id),
    interrupted_operation_id TEXT,
    guidance                TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_git_policy_versions (
    policy_version_id       TEXT PRIMARY KEY,
    version                 TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_git_repos_ws ON sovereign_git_repositories(workspace_root_id, repository_state);
CREATE INDEX IF NOT EXISTS idx_git_props_repo ON sovereign_git_operation_proposals(repository_id, state);
CREATE INDEX IF NOT EXISTS idx_git_ops_repo ON sovereign_git_operations(repository_id, created_at);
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


MIGRATION_V0026 = _MigrationDefinition()
