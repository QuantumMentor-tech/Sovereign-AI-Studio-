"""
Migration v0017: planning-task-decomposition — Step 45.
Additive. Creates normalized tables for execution plans, plan steps,
directed acyclic dependencies, step input/output metadata, validations, and revisions.
Never creates execution-run tables or stores credentials/private paths/hidden reasoning.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0017"]

VERSION = 17
NAME = "planning-task-decomposition"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds execution plan, step, dependency, input/output, validation, and revision tables for Step 45."
AFFECTED_COMPONENTS = ["database", "planning"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_execution_plans (
    plan_id                TEXT PRIMARY KEY,
    task_request_id        TEXT NOT NULL,
    routing_decision_id    TEXT,
    plan_version           INTEGER NOT NULL DEFAULT 1,
    title                  TEXT NOT NULL,
    summary                TEXT NOT NULL,
    state                  TEXT NOT NULL,
    planning_strategy      TEXT NOT NULL,
    complexity             TEXT NOT NULL,
    risk_level             TEXT NOT NULL,
    estimated_step_count   INTEGER NOT NULL DEFAULT 1,
    human_checkpoint_count INTEGER NOT NULL DEFAULT 0,
    supersedes_plan_id     TEXT,
    revision               INTEGER NOT NULL DEFAULT 1,
    created_at             TEXT NOT NULL,
    updated_at             TEXT NOT NULL,
    expires_at             TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_exec_plans_task
    ON sovereign_execution_plans(task_request_id, created_at);

CREATE TABLE IF NOT EXISTS sovereign_execution_plan_steps (
    plan_step_id                TEXT PRIMARY KEY,
    plan_id                     TEXT NOT NULL,
    sequence_hint               INTEGER NOT NULL,
    title                       TEXT NOT NULL,
    description                 TEXT NOT NULL,
    step_kind                   TEXT NOT NULL,
    required_capabilities_json  TEXT NOT NULL DEFAULT '[]',
    preferred_route_type        TEXT,
    preferred_target_id         TEXT,
    risk_level                  TEXT NOT NULL,
    requires_human_confirmation INTEGER NOT NULL DEFAULT 0,
    requires_human_review       INTEGER NOT NULL DEFAULT 0,
    estimated_effort            TEXT NOT NULL DEFAULT 'medium',
    state                       TEXT NOT NULL DEFAULT 'proposed',
    revision                    INTEGER NOT NULL DEFAULT 1,
    created_at                  TEXT NOT NULL,
    updated_at                  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_exec_plan_steps_plan
    ON sovereign_execution_plan_steps(plan_id, sequence_hint);

CREATE TABLE IF NOT EXISTS sovereign_execution_plan_dependencies (
    dependency_id       TEXT PRIMARY KEY,
    plan_id             TEXT NOT NULL,
    predecessor_step_id TEXT NOT NULL,
    successor_step_id   TEXT NOT NULL,
    created_at          TEXT NOT NULL,
    UNIQUE(plan_id, predecessor_step_id, successor_step_id)
);

CREATE TABLE IF NOT EXISTS sovereign_execution_plan_inputs (
    plan_step_input_id TEXT PRIMARY KEY,
    plan_step_id       TEXT NOT NULL,
    input_key          TEXT NOT NULL,
    input_kind         TEXT NOT NULL,
    source_reference   TEXT NOT NULL,
    required           INTEGER NOT NULL DEFAULT 1,
    description        TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS sovereign_execution_plan_outputs (
    plan_step_output_id TEXT PRIMARY KEY,
    plan_step_id        TEXT NOT NULL,
    output_key          TEXT NOT NULL,
    output_kind         TEXT NOT NULL,
    required            INTEGER NOT NULL DEFAULT 1,
    description         TEXT NOT NULL DEFAULT '',
    maximum_size_hint   TEXT NOT NULL DEFAULT 'medium'
);

CREATE TABLE IF NOT EXISTS sovereign_execution_plan_validations (
    validation_id  TEXT PRIMARY KEY,
    plan_id        TEXT NOT NULL,
    category       TEXT NOT NULL,
    result         TEXT NOT NULL,
    step_id        TEXT,
    message        TEXT NOT NULL,
    created_at     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_execution_plan_revisions (
    revision_record_id TEXT PRIMARY KEY,
    plan_id            TEXT NOT NULL,
    revision_number    INTEGER NOT NULL,
    prior_plan_id      TEXT,
    change_summary     TEXT NOT NULL,
    created_at         TEXT NOT NULL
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


MIGRATION_V0017 = _MigrationDefinition()
