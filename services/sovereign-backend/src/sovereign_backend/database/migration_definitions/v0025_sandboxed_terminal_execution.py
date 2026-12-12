"""
Migration v0025: sandboxed-terminal-execution — Step 53.
Additive. Creates normalized tables for sandbox backends, static command profiles,
command profile versions, command proposals, terminal executions, output metadata,
sandbox snapshots, sandbox change sets, and cleanup records.
Never stores executable paths, host credentials, or raw environment dumps.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0025"]

VERSION = 25
NAME = "sandboxed-terminal-execution"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds sandbox backend, command profile, proposal, terminal execution, snapshot, change-set, and cleanup tables for Step 53."
AFFECTED_COMPONENTS = ["database", "terminal_tools"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_sandbox_backends (
    backend_id                  TEXT PRIMARY KEY,
    backend_type                TEXT NOT NULL,
    security_level              TEXT NOT NULL,
    version                     TEXT NOT NULL,
    platform                    TEXT NOT NULL,
    filesystem_isolation        INTEGER NOT NULL DEFAULT 0,
    network_isolation           INTEGER NOT NULL DEFAULT 0,
    process_isolation           INTEGER NOT NULL DEFAULT 0,
    resource_limits             INTEGER NOT NULL DEFAULT 0,
    workspace_snapshot_support  INTEGER NOT NULL DEFAULT 0,
    change_detection_support    INTEGER NOT NULL DEFAULT 0,
    availability_state          TEXT NOT NULL,
    safe_warnings_json          TEXT NOT NULL DEFAULT '[]',
    last_probe_at               TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_command_profiles (
    command_profile_id          TEXT PRIMARY KEY,
    display_name                TEXT NOT NULL,
    safe_executable_name        TEXT NOT NULL,
    version                     TEXT NOT NULL,
    required_security_level     TEXT NOT NULL,
    sandbox_mode                TEXT NOT NULL,
    risk_level                  TEXT NOT NULL,
    requires_high_risk_confirm  INTEGER NOT NULL DEFAULT 0,
    created_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_command_profile_versions (
    profile_version_id          TEXT PRIMARY KEY,
    command_profile_id          TEXT NOT NULL REFERENCES sovereign_command_profiles(command_profile_id),
    version                     TEXT NOT NULL,
    profile_json                TEXT NOT NULL,
    profile_checksum            TEXT NOT NULL,
    created_at                  TEXT NOT NULL,
    UNIQUE(command_profile_id, version)
);

CREATE TABLE IF NOT EXISTS sovereign_command_proposals (
    command_proposal_id         TEXT PRIMARY KEY,
    workspace_root_id           TEXT NOT NULL,
    command_profile_id          TEXT NOT NULL,
    command_profile_version     TEXT NOT NULL,
    safe_executable_name        TEXT NOT NULL,
    logical_arguments_json      TEXT NOT NULL DEFAULT '[]',
    display_command             TEXT NOT NULL,
    sandbox_backend_id          TEXT NOT NULL,
    sandbox_security_level      TEXT NOT NULL,
    sandbox_mode                TEXT NOT NULL,
    network_policy              TEXT NOT NULL,
    resource_limits_json        TEXT NOT NULL DEFAULT '{}',
    working_directory_relative  TEXT NOT NULL DEFAULT '',
    risk_level                  TEXT NOT NULL,
    state                       TEXT NOT NULL,
    expires_at                  TEXT NOT NULL,
    revision                    INTEGER NOT NULL DEFAULT 1,
    created_at                  TEXT NOT NULL,
    updated_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_terminal_executions (
    execution_id                TEXT PRIMARY KEY,
    command_proposal_id         TEXT NOT NULL REFERENCES sovereign_command_proposals(command_proposal_id),
    workspace_root_id           TEXT NOT NULL,
    command_profile_id          TEXT NOT NULL,
    sandbox_backend_id          TEXT NOT NULL,
    sandbox_security_level      TEXT NOT NULL,
    sandbox_mode                TEXT NOT NULL,
    authorization_grant_id      TEXT NOT NULL,
    state                       TEXT NOT NULL,
    exit_code                   INTEGER,
    failure_code                TEXT,
    stdout_text                 TEXT NOT NULL DEFAULT '',
    stderr_text                 TEXT NOT NULL DEFAULT '',
    stdout_bytes                INTEGER NOT NULL DEFAULT 0,
    stderr_bytes                INTEGER NOT NULL DEFAULT 0,
    truncated                   INTEGER NOT NULL DEFAULT 0,
    cleanup_status              TEXT NOT NULL DEFAULT 'pending',
    duration_ms                 INTEGER NOT NULL DEFAULT 0,
    started_at                  TEXT,
    completed_at                TEXT,
    created_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_terminal_output_metadata (
    output_meta_id              TEXT PRIMARY KEY,
    execution_id                TEXT NOT NULL REFERENCES sovereign_terminal_executions(execution_id),
    sequence                    INTEGER NOT NULL,
    stream                      TEXT NOT NULL,
    byte_count                  INTEGER NOT NULL,
    occurred_at                 TEXT NOT NULL,
    UNIQUE(execution_id, sequence)
);

CREATE TABLE IF NOT EXISTS sovereign_sandbox_snapshots (
    snapshot_id                 TEXT PRIMARY KEY,
    execution_id                TEXT NOT NULL,
    workspace_root_id           TEXT NOT NULL,
    entry_count                 INTEGER NOT NULL DEFAULT 0,
    total_bytes                 INTEGER NOT NULL DEFAULT 0,
    manifest_json               TEXT NOT NULL DEFAULT '{}',
    created_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_sandbox_change_sets (
    change_set_id               TEXT PRIMARY KEY,
    execution_id                TEXT NOT NULL REFERENCES sovereign_terminal_executions(execution_id),
    workspace_root_id           TEXT NOT NULL,
    changes_json                TEXT NOT NULL DEFAULT '[]',
    imported_proposal_id        TEXT,
    created_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_sandbox_cleanup_records (
    cleanup_id                  TEXT PRIMARY KEY,
    execution_id                TEXT NOT NULL REFERENCES sovereign_terminal_executions(execution_id),
    status                      TEXT NOT NULL,
    detail                      TEXT NOT NULL DEFAULT '',
    cleaned_at                  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_cmd_proposals_root ON sovereign_command_proposals(workspace_root_id, state);
CREATE INDEX IF NOT EXISTS idx_term_execs_proposal ON sovereign_terminal_executions(command_proposal_id, created_at);
CREATE INDEX IF NOT EXISTS idx_term_execs_state ON sovereign_terminal_executions(state);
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


MIGRATION_V0025 = _MigrationDefinition()
