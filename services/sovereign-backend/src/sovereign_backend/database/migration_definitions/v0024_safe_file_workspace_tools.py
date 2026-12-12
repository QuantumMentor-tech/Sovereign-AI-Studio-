"""
Migration v0024: safe-file-workspace-tools — Step 52.
Additive. Creates normalized tables for workspace roots (private canonical paths
stay backend-only), change proposals, proposal items, change operations,
bounded snapshots, quarantine items, rollback operations, and policy versions.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0024"]

VERSION = 24
NAME = "safe-file-workspace-tools"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds sandboxed workspace root, change proposal, snapshot, quarantine, and rollback tables for Step 52."
AFFECTED_COMPONENTS = ["database", "workspace_tools"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_workspace_roots (
    workspace_root_id       TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    workspace_id            TEXT,
    safe_name               TEXT NOT NULL,
    private_canonical_path  TEXT NOT NULL,
    platform                TEXT NOT NULL,
    availability_state      TEXT NOT NULL,
    policy_version          TEXT NOT NULL,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL,
    last_validated_at       TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_workspace_change_proposals (
    change_proposal_id      TEXT PRIMARY KEY,
    workspace_root_id       TEXT NOT NULL REFERENCES sovereign_workspace_roots(workspace_root_id),
    operation_kind          TEXT NOT NULL,
    state                   TEXT NOT NULL,
    safe_summary            TEXT NOT NULL,
    risk_level              TEXT NOT NULL,
    required_permissions_json TEXT NOT NULL DEFAULT '[]',
    expected_revisions_json TEXT NOT NULL DEFAULT '{}',
    preview_json            TEXT NOT NULL DEFAULT '{}',
    expires_at              TEXT NOT NULL,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_workspace_change_proposal_items (
    item_id                 TEXT PRIMARY KEY,
    change_proposal_id      TEXT NOT NULL REFERENCES sovereign_workspace_change_proposals(change_proposal_id),
    relative_path           TEXT NOT NULL,
    destination_relative_path TEXT,
    item_action             TEXT NOT NULL,
    old_digest              TEXT,
    new_digest              TEXT,
    unified_diff            TEXT,
    new_content_text        TEXT,
    changed_line_count      INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS sovereign_workspace_change_operations (
    change_operation_id     TEXT PRIMARY KEY,
    change_proposal_id      TEXT NOT NULL REFERENCES sovereign_workspace_change_proposals(change_proposal_id),
    workspace_root_id       TEXT NOT NULL REFERENCES sovereign_workspace_roots(workspace_root_id),
    operation_kind          TEXT NOT NULL,
    relative_path           TEXT NOT NULL,
    state                   TEXT NOT NULL,
    authorization_grant_id  TEXT NOT NULL,
    snapshot_id             TEXT,
    pre_digest              TEXT,
    post_digest             TEXT,
    started_at              TEXT NOT NULL,
    completed_at            TEXT,
    failure_code            TEXT,
    trace_id                TEXT,
    span_id                 TEXT,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_workspace_change_snapshots (
    snapshot_id             TEXT PRIMARY KEY,
    workspace_root_id       TEXT NOT NULL REFERENCES sovereign_workspace_roots(workspace_root_id),
    operation_kind          TEXT NOT NULL,
    original_relative_path  TEXT NOT NULL,
    destination_relative_path TEXT,
    prior_existed           INTEGER NOT NULL DEFAULT 1,
    prior_bytes_b64         TEXT,
    prior_digest            TEXT,
    post_digest             TEXT,
    byte_size               INTEGER NOT NULL DEFAULT 0,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_workspace_quarantine_items (
    quarantine_id           TEXT PRIMARY KEY,
    workspace_root_id       TEXT NOT NULL REFERENCES sovereign_workspace_roots(workspace_root_id),
    original_relative_path  TEXT NOT NULL,
    item_kind               TEXT NOT NULL,
    quarantine_storage_name TEXT NOT NULL,
    content_sha256          TEXT NOT NULL,
    byte_size               INTEGER NOT NULL DEFAULT 0,
    state                   TEXT NOT NULL DEFAULT 'quarantined',
    quarantined_at          TEXT NOT NULL,
    restored_at             TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_workspace_rollback_operations (
    rollback_operation_id   TEXT PRIMARY KEY,
    change_operation_id     TEXT NOT NULL REFERENCES sovereign_workspace_change_operations(change_operation_id),
    workspace_root_id       TEXT NOT NULL REFERENCES sovereign_workspace_roots(workspace_root_id),
    snapshot_id             TEXT NOT NULL,
    authorization_grant_id  TEXT NOT NULL,
    state                   TEXT NOT NULL,
    failure_code            TEXT,
    created_at              TEXT NOT NULL,
    completed_at            TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_workspace_tool_policy_versions (
    policy_version_id       TEXT PRIMARY KEY,
    version                 TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ws_roots_project ON sovereign_workspace_roots(project_id, workspace_id);
CREATE INDEX IF NOT EXISTS idx_ws_proposals_root ON sovereign_workspace_change_proposals(workspace_root_id, state);
CREATE INDEX IF NOT EXISTS idx_ws_ops_root ON sovereign_workspace_change_operations(workspace_root_id, created_at);
CREATE INDEX IF NOT EXISTS idx_ws_quarantine_root ON sovereign_workspace_quarantine_items(workspace_root_id, state);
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


MIGRATION_V0024 = _MigrationDefinition()
