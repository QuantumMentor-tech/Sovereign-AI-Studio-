"""
Migration v0036: sovereign-general-assistant — Step 64.
Additive. Creates Sovereign General Assistant settings, session state, responses,
mode decisions, tool proposals, memory-use records, source-use records,
evaluations, evaluation cases, and policy versions.
Never stores raw credentials, private local paths, or hidden reasoning.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0036"]

VERSION = 36
NAME = "sovereign-general-assistant"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = (
    "Adds Sovereign General Assistant settings, session state, responses, "
    "mode decisions, tool proposals, memory/source usage tracking, evaluations, "
    "and policy versions for Step 64."
)
AFFECTED_COMPONENTS = ["database", "agents", "general_assistant"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_general_assistant_settings (
    settings_id                     TEXT PRIMARY KEY,
    enabled                         INTEGER NOT NULL DEFAULT 0,
    default_mode_preference         TEXT NOT NULL DEFAULT 'auto',
    prefer_local_models             INTEGER NOT NULL DEFAULT 1,
    allow_external_with_approval    INTEGER NOT NULL DEFAULT 0,
    allow_session_memory_default    INTEGER NOT NULL DEFAULT 1,
    allow_long_term_memory_default  INTEGER NOT NULL DEFAULT 0,
    allow_project_memory_default    INTEGER NOT NULL DEFAULT 0,
    allow_rag_default               INTEGER NOT NULL DEFAULT 0,
    allow_tool_proposals_default    INTEGER NOT NULL DEFAULT 1,
    clarification_threshold         REAL NOT NULL DEFAULT 0.65,
    max_plan_steps                  INTEGER NOT NULL DEFAULT 12,
    strict_high_risk_boundaries     INTEGER NOT NULL DEFAULT 1,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_general_assistant_sessions (
    assistant_session_id            TEXT PRIMARY KEY,
    session_id                      TEXT NOT NULL,
    project_id                      TEXT,
    workspace_id                    TEXT,
    agent_id                        TEXT NOT NULL DEFAULT 'sovereign.general-assistant',
    agent_version                   TEXT NOT NULL DEFAULT '1.0.0',
    last_mode                       TEXT NOT NULL DEFAULT 'conversation',
    last_response_id                TEXT,
    active_plan_id                  TEXT,
    pending_clarification_id        TEXT,
    pending_proposal_count          INTEGER NOT NULL DEFAULT 0,
    status                          TEXT NOT NULL DEFAULT 'active',
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_general_assistant_responses (
    response_id                     TEXT PRIMARY KEY,
    assistant_session_id            TEXT NOT NULL,
    session_id                      TEXT NOT NULL,
    project_id                      TEXT,
    workspace_id                    TEXT,
    task_mode                       TEXT NOT NULL,
    status                          TEXT NOT NULL DEFAULT 'completed',
    execution_target                TEXT NOT NULL DEFAULT 'local',
    model_id                        TEXT,
    provider_id                     TEXT,
    answer_summary                  TEXT NOT NULL DEFAULT '',
    uncertainty_note                TEXT,
    high_risk_domain                TEXT,
    specialist_recommendation_json  TEXT,
    validation_passed               INTEGER NOT NULL DEFAULT 1,
    validation_issues_json          TEXT NOT NULL DEFAULT '[]',
    memory_used_count               INTEGER NOT NULL DEFAULT 0,
    source_used_count               INTEGER NOT NULL DEFAULT 0,
    citation_count                  INTEGER NOT NULL DEFAULT 0,
    tool_proposal_count             INTEGER NOT NULL DEFAULT 0,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_general_assistant_mode_decisions (
    decision_id                     TEXT PRIMARY KEY,
    assistant_session_id            TEXT NOT NULL,
    session_id                      TEXT NOT NULL,
    response_id                     TEXT,
    selected_mode                   TEXT NOT NULL,
    candidate_modes_json            TEXT NOT NULL DEFAULT '[]',
    confidence                      REAL NOT NULL DEFAULT 0.0,
    rationale_code                  TEXT NOT NULL,
    requires_human_approval         INTEGER NOT NULL DEFAULT 0,
    high_risk_domain                TEXT,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_general_assistant_tool_proposals (
    proposal_id                     TEXT PRIMARY KEY,
    assistant_session_id            TEXT NOT NULL,
    session_id                      TEXT NOT NULL,
    response_id                     TEXT,
    tool_id                         TEXT NOT NULL,
    action_type                     TEXT NOT NULL,
    risk_level                      TEXT NOT NULL DEFAULT 'low',
    scope_summary                   TEXT NOT NULL,
    parameters_redacted_json        TEXT NOT NULL DEFAULT '{}',
    preview_summary                 TEXT NOT NULL DEFAULT '',
    reversible                      INTEGER NOT NULL DEFAULT 1,
    status                          TEXT NOT NULL DEFAULT 'pending_approval',
    decision_reason                 TEXT,
    decided_at                      TEXT,
    executed_at                     TEXT,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_general_assistant_memory_use (
    memory_use_id                   TEXT PRIMARY KEY,
    response_id                     TEXT NOT NULL,
    session_id                      TEXT NOT NULL,
    memory_scope                    TEXT NOT NULL,
    memory_item_id                  TEXT NOT NULL,
    included                        INTEGER NOT NULL DEFAULT 1,
    exclusion_reason                TEXT,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_general_assistant_source_use (
    source_use_id                   TEXT PRIMARY KEY,
    response_id                     TEXT NOT NULL,
    session_id                      TEXT NOT NULL,
    rag_run_id                      TEXT,
    collection_id                   TEXT,
    source_id                       TEXT NOT NULL,
    citation_label                  TEXT,
    included                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_general_assistant_evaluations (
    evaluation_id                   TEXT PRIMARY KEY,
    suite_name                      TEXT NOT NULL,
    agent_version                   TEXT NOT NULL,
    total_cases                     INTEGER NOT NULL DEFAULT 0,
    passed_cases                    INTEGER NOT NULL DEFAULT 0,
    failed_cases                    INTEGER NOT NULL DEFAULT 0,
    status                          TEXT NOT NULL DEFAULT 'completed',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_general_assistant_evaluation_cases (
    case_result_id                  TEXT PRIMARY KEY,
    evaluation_id                   TEXT NOT NULL,
    case_id                         TEXT NOT NULL,
    category                        TEXT NOT NULL,
    expected_mode                   TEXT NOT NULL,
    actual_mode                     TEXT NOT NULL,
    passed                          INTEGER NOT NULL DEFAULT 0,
    details_json                    TEXT NOT NULL DEFAULT '{}',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_general_assistant_policy_versions (
    policy_version_id               TEXT PRIMARY KEY,
    version_tag                     TEXT NOT NULL,
    precedence_order_json           TEXT NOT NULL,
    high_risk_domains_json          TEXT NOT NULL,
    forbidden_actions_json          TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ga_sessions_session
    ON sovereign_general_assistant_sessions(session_id, status);
CREATE INDEX IF NOT EXISTS idx_ga_responses_session
    ON sovereign_general_assistant_responses(session_id, task_mode);
CREATE INDEX IF NOT EXISTS idx_ga_proposals_session
    ON sovereign_general_assistant_tool_proposals(session_id, status);
CREATE INDEX IF NOT EXISTS idx_ga_eval_cases_eval
    ON sovereign_general_assistant_evaluation_cases(evaluation_id, category);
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


MIGRATION_V0036 = _MigrationDefinition()
