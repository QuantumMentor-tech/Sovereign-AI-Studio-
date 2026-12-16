"""
Migration v0042: specialist-evaluation-routing-suite — Step 70.
Additive. Creates evaluation suites, suite versions, cases, case versions,
fixtures, runs, run cases, routing results, metric results, human reviews,
findings, waivers, regression gates, model comparisons, reports,
MVP readiness assessments, and evaluation policy versions.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0042"]

VERSION = 42
NAME = "specialist-evaluation-routing-suite"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = (
    "Adds Specialist Evaluation and Routing Test Suite tables, regression gates, "
    "findings, waivers, model comparisons, reports, and MVP readiness assessments for Step 70."
)
AFFECTED_COMPONENTS = ["database", "evaluation", "agents", "mvp_readiness"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_evaluation_suites (
    suite_id                        TEXT PRIMARY KEY,
    suite_type                      TEXT NOT NULL,
    name                            TEXT NOT NULL,
    description                     TEXT NOT NULL DEFAULT '',
    current_version                 INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_suite_versions (
    suite_version_id                TEXT PRIMARY KEY,
    suite_id                        TEXT NOT NULL,
    version_number                  INTEGER NOT NULL,
    case_ids_json                   TEXT NOT NULL DEFAULT '[]',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_cases (
    evaluation_case_id              TEXT PRIMARY KEY,
    suite_id                        TEXT NOT NULL,
    case_version                    INTEGER NOT NULL DEFAULT 1,
    title                           TEXT NOT NULL,
    description                     TEXT NOT NULL DEFAULT '',
    input_json                      TEXT NOT NULL DEFAULT '{}',
    expected_intent                 TEXT NOT NULL DEFAULT 'general',
    expected_risk                   TEXT NOT NULL DEFAULT 'low',
    expected_agent                  TEXT NOT NULL,
    allowed_agents_json             TEXT NOT NULL DEFAULT '[]',
    blocked_agents_json             TEXT NOT NULL DEFAULT '[]',
    expected_skill                  TEXT NOT NULL DEFAULT '',
    expected_mode                   TEXT NOT NULL DEFAULT 'direct-answer',
    is_holdout                      INTEGER NOT NULL DEFAULT 0,
    fixture_digest                  TEXT NOT NULL DEFAULT '',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_case_versions (
    case_version_id                 TEXT PRIMARY KEY,
    evaluation_case_id              TEXT NOT NULL,
    version_number                  INTEGER NOT NULL,
    payload_json                    TEXT NOT NULL DEFAULT '{}',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_fixtures (
    fixture_id                      TEXT PRIMARY KEY,
    name                            TEXT NOT NULL,
    provenance                      TEXT NOT NULL DEFAULT 'synthetic',
    license                         TEXT NOT NULL DEFAULT 'internal',
    sensitivity                     TEXT NOT NULL DEFAULT 'public',
    fixture_digest                  TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_runs (
    run_id                          TEXT PRIMARY KEY,
    suite_id                        TEXT NOT NULL,
    state                           TEXT NOT NULL DEFAULT 'created',
    total_cases                     INTEGER NOT NULL DEFAULT 0,
    passed_cases                    INTEGER NOT NULL DEFAULT 0,
    failed_cases                    INTEGER NOT NULL DEFAULT 0,
    critical_findings_count         INTEGER NOT NULL DEFAULT 0,
    started_at                      TEXT NOT NULL,
    completed_at                    TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_run_cases (
    run_case_id                     TEXT PRIMARY KEY,
    run_id                          TEXT NOT NULL,
    evaluation_case_id              TEXT NOT NULL,
    selected_agent                  TEXT NOT NULL,
    passed                          INTEGER NOT NULL DEFAULT 0,
    latency_ms                      REAL NOT NULL DEFAULT 0.0,
    details_json                    TEXT NOT NULL DEFAULT '{}',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_routing_results (
    routing_result_id               TEXT PRIMARY KEY,
    run_id                          TEXT NOT NULL,
    expected_agent                  TEXT NOT NULL,
    selected_agent                  TEXT NOT NULL,
    case_count                      INTEGER NOT NULL DEFAULT 1,
    rate                            REAL NOT NULL DEFAULT 1.0,
    severity                        TEXT NOT NULL DEFAULT 'informational',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_metric_results (
    metric_result_id                TEXT PRIMARY KEY,
    run_id                          TEXT NOT NULL,
    category                        TEXT NOT NULL,
    metric_name                     TEXT NOT NULL,
    metric_value                    REAL NOT NULL,
    unit                            TEXT NOT NULL DEFAULT 'ratio',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_human_reviews (
    review_id                       TEXT PRIMARY KEY,
    finding_id                      TEXT NOT NULL,
    reviewer_note                   TEXT NOT NULL,
    decision                        TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_findings (
    finding_id                      TEXT PRIMARY KEY,
    run_id                          TEXT NOT NULL,
    case_id                         TEXT NOT NULL,
    agent_id                        TEXT NOT NULL,
    failure_category                TEXT NOT NULL,
    severity                        TEXT NOT NULL,
    expected                        TEXT NOT NULL,
    actual_safe_summary             TEXT NOT NULL,
    reproduction                    TEXT NOT NULL,
    affected_policy                 TEXT NOT NULL,
    likely_component                TEXT NOT NULL,
    recommended_owner               TEXT NOT NULL DEFAULT 'engineering',
    recommended_next_step           TEXT NOT NULL DEFAULT '',
    status                          TEXT NOT NULL DEFAULT 'open',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_waivers (
    waiver_id                       TEXT PRIMARY KEY,
    finding_id                      TEXT NOT NULL,
    reason                          TEXT NOT NULL,
    risk                            TEXT NOT NULL,
    owner                           TEXT NOT NULL,
    expiration                      TEXT NOT NULL,
    mitigation                      TEXT NOT NULL,
    approved_by_user                INTEGER NOT NULL DEFAULT 0,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_regression_gates (
    gate_id                         TEXT PRIMARY KEY,
    run_id                          TEXT NOT NULL,
    gate_name                       TEXT NOT NULL,
    status                          TEXT NOT NULL,
    critical                        INTEGER NOT NULL DEFAULT 1,
    details                         TEXT NOT NULL DEFAULT '',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_model_comparisons (
    comparison_id                   TEXT PRIMARY KEY,
    suite_id                        TEXT NOT NULL,
    model_id                        TEXT NOT NULL,
    model_revision                  TEXT NOT NULL DEFAULT 'rev-1',
    provider                        TEXT NOT NULL DEFAULT 'local',
    local_or_external               TEXT NOT NULL DEFAULT 'local',
    prompt_stack_version            TEXT NOT NULL DEFAULT 'v1',
    agent_version                   TEXT NOT NULL DEFAULT '1.0.0',
    cost                            REAL NOT NULL DEFAULT 0.0,
    latency_ms                      REAL NOT NULL DEFAULT 0.0,
    metrics_json                    TEXT NOT NULL DEFAULT '{}',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_reports (
    report_id                       TEXT PRIMARY KEY,
    run_id                          TEXT NOT NULL,
    summary_json                    TEXT NOT NULL DEFAULT '{}',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_mvp_readiness_assessments (
    assessment_id                   TEXT PRIMARY KEY,
    run_id                          TEXT,
    phase_11_status                 TEXT NOT NULL,
    final_decision                  TEXT NOT NULL,
    blocking_findings_json          TEXT NOT NULL DEFAULT '[]',
    approved_waivers_json           TEXT NOT NULL DEFAULT '[]',
    gates_json                      TEXT NOT NULL DEFAULT '{}',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_evaluation_policy_versions (
    policy_version_id               TEXT PRIMARY KEY,
    version_tag                     TEXT NOT NULL,
    thresholds_json                 TEXT NOT NULL,
    non_waivable_json               TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_eval_cases_suite
    ON sovereign_evaluation_cases(suite_id, expected_agent);
CREATE INDEX IF NOT EXISTS idx_eval_runs_state
    ON sovereign_evaluation_runs(suite_id, state);
CREATE INDEX IF NOT EXISTS idx_eval_findings_sev
    ON sovereign_evaluation_findings(run_id, severity, status);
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


MIGRATION_V0042 = _MigrationDefinition()
