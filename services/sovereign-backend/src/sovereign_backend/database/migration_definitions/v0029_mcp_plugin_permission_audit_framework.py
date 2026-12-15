"""
Migration v0029: mcp-plugin-permission-audit-framework — Step 57.
Additive. Creates normalized tables for MCP servers, versions, capability snapshots,
normalized tools/resources/prompts, sessions, plugin packages, versions, installations,
enable states, extension permissions, runtime sessions, failures, quarantine records,
audit events, publishers, and trust records.
Never stores raw credentials, private paths, or full tool inputs/outputs.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0029"]

VERSION = 29
NAME = "mcp-plugin-permission-audit-framework"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds MCP server, plugin package, signature/trust, permission, quarantine, and audit tables for Step 57."
AFFECTED_COMPONENTS = ["database", "extensions", "mcp", "plugins"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_mcp_servers (
    mcp_server_id           TEXT PRIMARY KEY,
    display_name            TEXT NOT NULL,
    description             TEXT NOT NULL DEFAULT '',
    protocol_version        TEXT NOT NULL,
    transport_type          TEXT NOT NULL,
    trust_state             TEXT NOT NULL DEFAULT 'quarantined',
    lifecycle_state         TEXT NOT NULL DEFAULT 'registered',
    capabilities_json       TEXT NOT NULL DEFAULT '{}',
    tool_count              INTEGER NOT NULL DEFAULT 0,
    resource_count          INTEGER NOT NULL DEFAULT 0,
    prompt_count            INTEGER NOT NULL DEFAULT 0,
    permission_profile_json TEXT NOT NULL DEFAULT '[]',
    sandbox_profile         TEXT NOT NULL DEFAULT 'restricted',
    provenance_json         TEXT NOT NULL DEFAULT '{}',
    remote_origin           TEXT,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL,
    last_connected_at       TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_mcp_server_versions (
    version_id              TEXT PRIMARY KEY,
    mcp_server_id           TEXT NOT NULL REFERENCES sovereign_mcp_servers(mcp_server_id),
    protocol_version        TEXT NOT NULL,
    recorded_at             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_mcp_capability_snapshots (
    snapshot_id             TEXT PRIMARY KEY,
    mcp_server_id           TEXT NOT NULL REFERENCES sovereign_mcp_servers(mcp_server_id),
    capabilities_json       TEXT NOT NULL,
    captured_at             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_mcp_tools (
    normalized_tool_id      TEXT PRIMARY KEY,
    mcp_server_id           TEXT NOT NULL REFERENCES sovereign_mcp_servers(mcp_server_id),
    remote_tool_name        TEXT NOT NULL,
    description             TEXT NOT NULL DEFAULT '',
    input_schema_json       TEXT NOT NULL DEFAULT '{}',
    risk_level              TEXT NOT NULL DEFAULT 'moderate',
    required_permissions_json TEXT NOT NULL DEFAULT '[]',
    enabled                 INTEGER NOT NULL DEFAULT 0,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_mcp_resources (
    resource_id             TEXT PRIMARY KEY,
    mcp_server_id           TEXT NOT NULL REFERENCES sovereign_mcp_servers(mcp_server_id),
    uri                     TEXT NOT NULL,
    name                    TEXT NOT NULL,
    resource_class          TEXT NOT NULL DEFAULT 'unknown',
    mime_type               TEXT,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_mcp_prompts (
    prompt_id               TEXT PRIMARY KEY,
    mcp_server_id           TEXT NOT NULL REFERENCES sovereign_mcp_servers(mcp_server_id),
    name                    TEXT NOT NULL,
    description             TEXT NOT NULL DEFAULT '',
    arguments_json          TEXT NOT NULL DEFAULT '[]',
    untrusted_external      INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_mcp_sessions (
    mcp_session_id          TEXT PRIMARY KEY,
    mcp_server_id           TEXT NOT NULL REFERENCES sovereign_mcp_servers(mcp_server_id),
    state                   TEXT NOT NULL,
    notification_count      INTEGER NOT NULL DEFAULT 0,
    started_at              TEXT NOT NULL,
    ended_at                TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_extension_publishers (
    publisher_id            TEXT PRIMARY KEY,
    display_name            TEXT NOT NULL,
    key_fingerprint         TEXT NOT NULL,
    trust_state             TEXT NOT NULL DEFAULT 'untrusted',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_plugin_packages (
    plugin_id               TEXT PRIMARY KEY,
    display_name            TEXT NOT NULL,
    description             TEXT NOT NULL DEFAULT '',
    publisher               TEXT NOT NULL,
    license                 TEXT NOT NULL DEFAULT 'unknown',
    runtime_type            TEXT NOT NULL,
    signature_state         TEXT NOT NULL,
    state                   TEXT NOT NULL DEFAULT 'quarantined',
    package_checksum        TEXT NOT NULL,
    manifest_checksum       TEXT NOT NULL,
    current_version         TEXT NOT NULL,
    risk_level              TEXT NOT NULL DEFAULT 'low',
    permissions_json        TEXT NOT NULL DEFAULT '[]',
    sandbox_profile         TEXT NOT NULL DEFAULT 'restricted',
    provenance_json         TEXT NOT NULL DEFAULT '{}',
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_plugin_versions (
    plugin_version_id       TEXT PRIMARY KEY,
    plugin_id               TEXT NOT NULL REFERENCES sovereign_plugin_packages(plugin_id),
    implementation_version  TEXT NOT NULL,
    package_checksum        TEXT NOT NULL,
    manifest_checksum       TEXT NOT NULL,
    permissions_json        TEXT NOT NULL DEFAULT '[]',
    installed_at            TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_plugin_installations (
    installation_id         TEXT PRIMARY KEY,
    plugin_id               TEXT NOT NULL REFERENCES sovereign_plugin_packages(plugin_id),
    implementation_version  TEXT NOT NULL,
    state                   TEXT NOT NULL,
    installed_at            TEXT NOT NULL,
    uninstalled_at          TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_plugin_enable_states (
    plugin_id               TEXT PRIMARY KEY REFERENCES sovereign_plugin_packages(plugin_id),
    enabled                 INTEGER NOT NULL DEFAULT 0,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_extension_permissions (
    grant_id                TEXT PRIMARY KEY,
    subject_kind            TEXT NOT NULL,
    subject_id              TEXT NOT NULL,
    permission_name         TEXT NOT NULL,
    scope_json              TEXT NOT NULL DEFAULT '{}',
    granted                 INTEGER NOT NULL DEFAULT 0,
    expires_at              TEXT,
    revoked_at              TEXT,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_extension_runtime_sessions (
    runtime_session_id      TEXT PRIMARY KEY,
    plugin_id               TEXT NOT NULL REFERENCES sovereign_plugin_packages(plugin_id),
    runtime_type            TEXT NOT NULL,
    state                   TEXT NOT NULL,
    crash_count             INTEGER NOT NULL DEFAULT 0,
    started_at              TEXT NOT NULL,
    stopped_at              TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_extension_failures (
    failure_id              TEXT PRIMARY KEY,
    subject_kind            TEXT NOT NULL,
    subject_id              TEXT NOT NULL,
    failure_code            TEXT NOT NULL,
    safe_message            TEXT NOT NULL,
    occurred_at             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_extension_quarantine_records (
    quarantine_id           TEXT PRIMARY KEY,
    subject_kind            TEXT NOT NULL,
    subject_id              TEXT NOT NULL,
    display_name            TEXT NOT NULL,
    reason                  TEXT NOT NULL,
    signature_state         TEXT NOT NULL,
    validation_failures_json TEXT NOT NULL DEFAULT '[]',
    requested_permissions_json TEXT NOT NULL DEFAULT '[]',
    package_checksum        TEXT NOT NULL DEFAULT '',
    status                  TEXT NOT NULL DEFAULT 'quarantined',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_extension_audit_events (
    audit_event_id          TEXT PRIMARY KEY,
    event_type              TEXT NOT NULL,
    subject_kind            TEXT NOT NULL,
    subject_id              TEXT NOT NULL,
    metadata_json           TEXT NOT NULL DEFAULT '{}',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_extension_trust_records (
    trust_record_id         TEXT PRIMARY KEY,
    publisher_id            TEXT NOT NULL,
    key_fingerprint         TEXT NOT NULL,
    decision                TEXT NOT NULL,
    decided_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_mcp_servers_state ON sovereign_mcp_servers(lifecycle_state, trust_state);
CREATE INDEX IF NOT EXISTS idx_plugin_pkgs_state ON sovereign_plugin_packages(state, signature_state);
CREATE INDEX IF NOT EXISTS idx_ext_audit_time ON sovereign_extension_audit_events(created_at, event_type);
CREATE INDEX IF NOT EXISTS idx_ext_quarantine_status ON sovereign_extension_quarantine_records(status, created_at);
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


MIGRATION_V0029 = _MigrationDefinition()
