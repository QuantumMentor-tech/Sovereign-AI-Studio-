"""
Migration v0018: agent-registry-skill-manifests — Step 46.
Additive. Creates normalized tables for declarative built-in agent definitions,
immutable versioned manifests, skill definitions, skill versions, agent-skill
assignments, registry validations, and agent enable states (default disabled).
Never creates agent execution tables.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0018"]

VERSION = 18
NAME = "agent-registry-skill-manifests"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds agent registry, skill manifest, assignment, validation, and enable-state tables for Step 46."
AFFECTED_COMPONENTS = ["database", "agents", "skills"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_agent_definitions (
    agent_id            TEXT PRIMARY KEY,
    display_name        TEXT NOT NULL,
    description         TEXT NOT NULL,
    agent_category      TEXT NOT NULL,
    current_version     TEXT NOT NULL,
    status              TEXT NOT NULL,
    risk_level          TEXT NOT NULL,
    human_review_policy TEXT NOT NULL,
    created_by          TEXT NOT NULL,
    created_at          TEXT NOT NULL,
    updated_at          TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_agent_versions (
    agent_version_id  TEXT PRIMARY KEY,
    agent_id          TEXT NOT NULL,
    version           TEXT NOT NULL,
    manifest_json     TEXT NOT NULL,
    manifest_checksum TEXT NOT NULL,
    status            TEXT NOT NULL,
    created_at        TEXT NOT NULL,
    superseded_at     TEXT,
    UNIQUE(agent_id, version)
);

CREATE TABLE IF NOT EXISTS sovereign_skill_definitions (
    skill_id        TEXT PRIMARY KEY,
    display_name    TEXT NOT NULL,
    description     TEXT NOT NULL,
    skill_category  TEXT NOT NULL,
    current_version TEXT NOT NULL,
    status          TEXT NOT NULL,
    risk_level      TEXT NOT NULL,
    created_by      TEXT NOT NULL,
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_skill_versions (
    skill_version_id  TEXT PRIMARY KEY,
    skill_id          TEXT NOT NULL,
    version           TEXT NOT NULL,
    manifest_json     TEXT NOT NULL,
    manifest_checksum TEXT NOT NULL,
    status            TEXT NOT NULL,
    created_at        TEXT NOT NULL,
    superseded_at     TEXT,
    UNIQUE(skill_id, version)
);

CREATE TABLE IF NOT EXISTS sovereign_agent_skill_assignments (
    assignment_id      TEXT PRIMARY KEY,
    agent_id           TEXT NOT NULL,
    agent_version      TEXT NOT NULL,
    skill_id           TEXT NOT NULL,
    skill_version      TEXT NOT NULL,
    assignment_type    TEXT NOT NULL,
    enabled            INTEGER NOT NULL DEFAULT 1,
    configuration_json TEXT NOT NULL DEFAULT '{}',
    revision           INTEGER NOT NULL DEFAULT 1,
    created_at         TEXT NOT NULL,
    updated_at         TEXT NOT NULL,
    UNIQUE(agent_id, skill_id)
);

CREATE TABLE IF NOT EXISTS sovereign_agent_registry_validations (
    validation_id TEXT PRIMARY KEY,
    entity_kind   TEXT NOT NULL,
    entity_id     TEXT NOT NULL,
    result        TEXT NOT NULL,
    field_name    TEXT,
    message       TEXT NOT NULL,
    created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_agent_enable_states (
    agent_enable_state_id TEXT PRIMARY KEY,
    agent_id              TEXT NOT NULL UNIQUE,
    enabled               INTEGER NOT NULL DEFAULT 0,
    revision              INTEGER NOT NULL DEFAULT 1,
    updated_at            TEXT NOT NULL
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


MIGRATION_V0018 = _MigrationDefinition()
