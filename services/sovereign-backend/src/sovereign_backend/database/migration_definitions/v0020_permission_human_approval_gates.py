"""
Migration v0020: permission-human-approval-gates — Step 48.
Additive. Creates normalized tables for immutable permission policy versions,
permission requirements, human approval requests and decisions, single-use
authorization grants, granted permissions/scopes, and revocations.
Never stores credentials or raw request content.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0020"]

VERSION = 20
NAME = "permission-human-approval-gates"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds deny-by-default permission, approval gate, grant, and revocation tables for Step 48."
AFFECTED_COMPONENTS = ["database", "authorization"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_permission_policy_versions (
    policy_version_id          TEXT PRIMARY KEY,
    permission_registry_version TEXT NOT NULL,
    approval_policy_version    TEXT NOT NULL,
    risk_policy_version        TEXT NOT NULL,
    provider_policy_version    TEXT NOT NULL,
    created_at                 TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_permission_requirements (
    requirement_id             TEXT PRIMARY KEY,
    plan_step_id               TEXT NOT NULL,
    selection_decision_id      TEXT NOT NULL,
    required_permissions_json  TEXT NOT NULL DEFAULT '[]',
    optional_permissions_json  TEXT NOT NULL DEFAULT '[]',
    unavailable_permissions_json TEXT NOT NULL DEFAULT '[]',
    blocked_permissions_json   TEXT NOT NULL DEFAULT '[]',
    resource_scopes_json       TEXT NOT NULL DEFAULT '[]',
    created_at                 TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_approval_requests (
    approval_request_id    TEXT PRIMARY KEY,
    plan_id                TEXT NOT NULL,
    plan_revision          INTEGER NOT NULL,
    plan_step_id           TEXT NOT NULL,
    selection_decision_id  TEXT NOT NULL,
    agent_id               TEXT NOT NULL,
    agent_version          TEXT NOT NULL,
    skill_id               TEXT NOT NULL,
    skill_version          TEXT NOT NULL,
    gate_kind              TEXT NOT NULL,
    risk_level             TEXT NOT NULL,
    approval_scope         TEXT NOT NULL,
    status                 TEXT NOT NULL,
    safe_action_summary    TEXT NOT NULL,
    data_categories_json   TEXT NOT NULL DEFAULT '[]',
    target_summary         TEXT NOT NULL,
    cost_summary           TEXT NOT NULL,
    permission_summary     TEXT NOT NULL,
    conditions_json        TEXT NOT NULL DEFAULT '{}',
    expires_at             TEXT NOT NULL,
    revision               INTEGER NOT NULL DEFAULT 1,
    created_at             TEXT NOT NULL,
    updated_at             TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_approval_req_status
    ON sovereign_approval_requests(status, gate_kind, created_at);

CREATE TABLE IF NOT EXISTS sovereign_approval_decisions (
    approval_decision_id TEXT PRIMARY KEY,
    approval_request_id  TEXT NOT NULL,
    decision             TEXT NOT NULL,
    approval_scope       TEXT NOT NULL,
    conditions_json      TEXT NOT NULL DEFAULT '{}',
    policy_version_id    TEXT NOT NULL,
    decided_at           TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_authorization_grants (
    authorization_grant_id TEXT PRIMARY KEY,
    approval_request_ids_json TEXT NOT NULL DEFAULT '[]',
    subject_kind           TEXT NOT NULL,
    agent_id               TEXT NOT NULL,
    agent_version          TEXT NOT NULL,
    skill_id               TEXT NOT NULL,
    skill_version          TEXT NOT NULL,
    plan_id                TEXT NOT NULL,
    plan_revision          INTEGER NOT NULL,
    plan_step_id           TEXT NOT NULL,
    selection_decision_id  TEXT NOT NULL,
    conditions_json        TEXT NOT NULL DEFAULT '{}',
    policy_version_id      TEXT NOT NULL,
    status                 TEXT NOT NULL,
    single_use             INTEGER NOT NULL DEFAULT 1,
    issued_at              TEXT NOT NULL,
    expires_at             TEXT NOT NULL,
    consumed_at            TEXT,
    revision               INTEGER NOT NULL DEFAULT 1
);

CREATE INDEX IF NOT EXISTS idx_auth_grants_step
    ON sovereign_authorization_grants(plan_step_id, status);

CREATE TABLE IF NOT EXISTS sovereign_authorization_grant_permissions (
    grant_permission_id    TEXT PRIMARY KEY,
    authorization_grant_id TEXT NOT NULL,
    permission_action      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_authorization_grant_scopes (
    grant_scope_id         TEXT PRIMARY KEY,
    authorization_grant_id TEXT NOT NULL,
    resource_kind          TEXT NOT NULL,
    resource_id            TEXT NOT NULL,
    ownership_constraint   TEXT NOT NULL,
    access_boundary        TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_authorization_revocations (
    revocation_id TEXT PRIMARY KEY,
    target_kind   TEXT NOT NULL,
    target_id     TEXT NOT NULL,
    reason_code   TEXT NOT NULL,
    revoked_at    TEXT NOT NULL
);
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


MIGRATION_V0020 = _MigrationDefinition()
