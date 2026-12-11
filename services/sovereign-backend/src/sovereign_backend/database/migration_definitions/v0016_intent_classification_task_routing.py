"""
Migration v0016: intent-classification-task-routing — Step 44.
Additive. Creates normalized tables for normalized task requests, intent/sensitivity
classifications, routing decisions, routing candidates, and policy evaluations.
Never stores hidden reasoning, raw classifier traces, provider credentials, or private paths.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0016"]

VERSION = 16
NAME = "intent-classification-task-routing"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds task request, classification, routing decision, candidate, and policy evaluation tables for Step 44."
AFFECTED_COMPONENTS = ["database", "orchestration"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_task_requests (
    task_request_id             TEXT PRIMARY KEY,
    project_id                  TEXT,
    workspace_id                TEXT,
    session_id                  TEXT,
    request_origin              TEXT NOT NULL,
    request_text                TEXT NOT NULL,
    requested_output_kind       TEXT NOT NULL,
    explicit_provider_preference TEXT,
    explicit_local_preference   INTEGER NOT NULL DEFAULT 1,
    allow_external_processing   INTEGER NOT NULL DEFAULT 0,
    status                      TEXT NOT NULL DEFAULT 'active',
    revision                    INTEGER NOT NULL DEFAULT 1,
    created_at                  TEXT NOT NULL,
    updated_at                  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_task_requests_project
    ON sovereign_task_requests(project_id, status, created_at);

CREATE TABLE IF NOT EXISTS sovereign_task_classifications (
    classification_id            TEXT PRIMARY KEY,
    task_request_id              TEXT NOT NULL,
    classifier_version           TEXT NOT NULL,
    primary_intent               TEXT NOT NULL,
    intent_subtype               TEXT,
    complexity_band              TEXT NOT NULL,
    ambiguity_state              TEXT NOT NULL,
    sensitivity_category         TEXT NOT NULL,
    capability_requirements_json TEXT NOT NULL DEFAULT '[]',
    confidence                   TEXT NOT NULL,
    warning_codes_json           TEXT NOT NULL DEFAULT '[]',
    created_at                   TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_task_classifications_request
    ON sovereign_task_classifications(task_request_id, created_at);

CREATE TABLE IF NOT EXISTS sovereign_routing_decisions (
    routing_decision_id     TEXT PRIMARY KEY,
    task_request_id         TEXT NOT NULL,
    classification_id       TEXT NOT NULL,
    router_version          TEXT NOT NULL,
    recommended_route_type  TEXT NOT NULL,
    recommended_target_id   TEXT,
    decision_state          TEXT NOT NULL,
    summary                 TEXT NOT NULL,
    primary_reasons_json    TEXT NOT NULL DEFAULT '[]',
    warning_codes_json      TEXT NOT NULL DEFAULT '[]',
    human_action_required   INTEGER NOT NULL DEFAULT 1,
    expires_at              TEXT NOT NULL,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_routing_decisions_request
    ON sovereign_routing_decisions(task_request_id, created_at);

CREATE TABLE IF NOT EXISTS sovereign_routing_candidates (
    routing_candidate_id     TEXT PRIMARY KEY,
    routing_decision_id      TEXT NOT NULL,
    route_type               TEXT NOT NULL,
    target_id                TEXT,
    eligible                 INTEGER NOT NULL,
    score                    REAL,
    capability_matches_json  TEXT NOT NULL DEFAULT '[]',
    blocking_reasons_json    TEXT NOT NULL DEFAULT '[]',
    warning_codes_json       TEXT NOT NULL DEFAULT '[]',
    privacy_state            TEXT NOT NULL,
    cost_state               TEXT NOT NULL,
    availability_state       TEXT NOT NULL,
    created_at               TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_routing_candidates_decision
    ON sovereign_routing_candidates(routing_decision_id);

CREATE TABLE IF NOT EXISTS sovereign_routing_policy_evaluations (
    policy_evaluation_id TEXT PRIMARY KEY,
    routing_decision_id  TEXT NOT NULL,
    policy_id            TEXT NOT NULL,
    policy_version       TEXT NOT NULL,
    result               TEXT NOT NULL,
    safe_reason_code     TEXT,
    created_at           TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_routing_policy_evals_decision
    ON sovereign_routing_policy_evaluations(routing_decision_id);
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


MIGRATION_V0016 = _MigrationDefinition()
