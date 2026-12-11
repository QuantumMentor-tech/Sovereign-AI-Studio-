"""
Migration v0019: model-selection-confidence-fallback-routing — Step 47.
Additive. Creates normalized tables for model-selection requests, policy-filtered
candidates, selection decisions, confidence evidence, fallback routes, fallback targets,
and immutable scoring policy versions.
Never creates execution-run tables or stores credentials, paths, prompts, or outputs.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0019"]

VERSION = 19
NAME = "model-selection-confidence-fallback-routing"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds model selection, confidence evidence, fallback routing, and scoring policy tables for Step 47."
AFFECTED_COMPONENTS = ["database", "selection"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_model_selection_requests (
    selection_request_id    TEXT PRIMARY KEY,
    task_request_id         TEXT NOT NULL,
    routing_decision_id     TEXT,
    plan_id                 TEXT NOT NULL,
    plan_revision           INTEGER NOT NULL,
    plan_step_id            TEXT NOT NULL,
    agent_id                TEXT NOT NULL,
    agent_version           TEXT NOT NULL,
    skill_id                TEXT NOT NULL,
    skill_version           TEXT NOT NULL,
    required_capabilities_json TEXT NOT NULL DEFAULT '[]',
    required_input_tokens   INTEGER NOT NULL,
    requested_output_tokens INTEGER NOT NULL,
    required_output_kind    TEXT NOT NULL,
    sensitivity_category    TEXT NOT NULL,
    local_only              INTEGER NOT NULL DEFAULT 1,
    external_allowed        INTEGER NOT NULL DEFAULT 0,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_sel_req_step
    ON sovereign_model_selection_requests(plan_step_id, created_at);

CREATE TABLE IF NOT EXISTS sovereign_model_selection_decisions (
    selection_decision_id  TEXT PRIMARY KEY,
    selection_request_id   TEXT NOT NULL,
    scoring_policy_id      TEXT NOT NULL,
    scoring_policy_version TEXT NOT NULL,
    primary_candidate_id   TEXT,
    selection_confidence   TEXT NOT NULL,
    decision_state         TEXT NOT NULL,
    safe_summary           TEXT NOT NULL,
    warning_codes_json     TEXT NOT NULL DEFAULT '[]',
    expires_at             TEXT NOT NULL,
    revision               INTEGER NOT NULL DEFAULT 1,
    created_at             TEXT NOT NULL,
    updated_at             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_model_selection_candidates (
    candidate_id            TEXT PRIMARY KEY,
    selection_decision_id   TEXT NOT NULL,
    execution_target_kind   TEXT NOT NULL,
    execution_target_id     TEXT NOT NULL,
    runtime_or_provider_id  TEXT,
    model_id                TEXT,
    profile_id              TEXT,
    eligible                INTEGER NOT NULL,
    score                   REAL NOT NULL,
    capability_match        TEXT NOT NULL,
    context_fit             TEXT NOT NULL,
    resource_fit            TEXT NOT NULL,
    provider_fit            TEXT NOT NULL,
    privacy_fit             TEXT NOT NULL,
    cost_fit                TEXT NOT NULL,
    confidence              TEXT NOT NULL,
    blocking_reasons_json   TEXT NOT NULL DEFAULT '[]',
    warning_codes_json      TEXT NOT NULL DEFAULT '[]',
    score_breakdown_json    TEXT NOT NULL DEFAULT '{}',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_model_selection_evidence (
    evidence_id           TEXT PRIMARY KEY,
    selection_decision_id TEXT NOT NULL,
    candidate_id          TEXT,
    evidence_type         TEXT NOT NULL,
    evidence_source       TEXT NOT NULL,
    confidence            TEXT NOT NULL,
    observed_value        TEXT NOT NULL,
    safe_summary          TEXT NOT NULL,
    observed_at           TEXT NOT NULL,
    expires_at            TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_fallback_routes (
    fallback_route_id         TEXT PRIMARY KEY,
    selection_decision_id     TEXT NOT NULL,
    route_confidence          TEXT NOT NULL,
    route_coverage            TEXT NOT NULL,
    target_count              INTEGER NOT NULL,
    uncovered_conditions_json TEXT NOT NULL DEFAULT '[]',
    status                    TEXT NOT NULL,
    revision                  INTEGER NOT NULL DEFAULT 1,
    created_at                TEXT NOT NULL,
    updated_at                TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_fallback_route_targets (
    fallback_target_id     TEXT PRIMARY KEY,
    fallback_route_id      TEXT NOT NULL,
    position               INTEGER NOT NULL,
    candidate_id           TEXT NOT NULL,
    execution_target_kind  TEXT NOT NULL,
    execution_target_id    TEXT NOT NULL,
    target_display_name    TEXT NOT NULL,
    confidence             TEXT NOT NULL,
    triggers_json          TEXT NOT NULL DEFAULT '[]',
    requires_step48_approval INTEGER NOT NULL DEFAULT 0,
    privacy_implication    TEXT NOT NULL,
    cost_implication       TEXT NOT NULL,
    UNIQUE(fallback_route_id, position),
    UNIQUE(fallback_route_id, execution_target_id)
);

CREATE TABLE IF NOT EXISTS sovereign_selection_policy_versions (
    scoring_policy_id      TEXT NOT NULL,
    scoring_policy_version TEXT NOT NULL,
    factor_weights_json    TEXT NOT NULL,
    hard_constraints_json  TEXT NOT NULL,
    created_at             TEXT NOT NULL,
    PRIMARY KEY(scoring_policy_id, scoring_policy_version)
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


MIGRATION_V0019 = _MigrationDefinition()
