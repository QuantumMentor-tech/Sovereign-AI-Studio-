"""
Migration v0022: task-history-observability-decision-tracing — Step 50.
Additive. Creates normalized tables for trace roots, spans, append-only
observability events, decision traces, decision factors, state transitions,
local performance metrics, metadata-only security audit events, retention
policies, retention runs, and sanitized diagnostic exports.
Never stores prompts, responses, reasoning, credentials, or private paths.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0022"]

VERSION = 22
NAME = "task-history-observability-decision-tracing"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds task history, distributed trace, decision trace, state transition, audit, retention, and diagnostic export tables for Step 50."
AFFECTED_COMPONENTS = ["database", "observability"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_trace_roots (
    trace_id                TEXT PRIMARY KEY,
    task_request_id         TEXT NOT NULL,
    project_id              TEXT,
    workspace_id            TEXT,
    safe_title              TEXT NOT NULL DEFAULT '',
    intent_category         TEXT,
    route_type              TEXT,
    status                  TEXT NOT NULL,
    first_event_at          TEXT NOT NULL,
    last_event_at           TEXT NOT NULL,
    event_count             INTEGER NOT NULL DEFAULT 0,
    span_count              INTEGER NOT NULL DEFAULT 0,
    warning_count           INTEGER NOT NULL DEFAULT 0,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_trace_spans (
    span_id                 TEXT PRIMARY KEY,
    trace_id                TEXT NOT NULL REFERENCES sovereign_trace_roots(trace_id),
    parent_span_id          TEXT,
    span_kind               TEXT NOT NULL,
    entity_kind             TEXT,
    entity_id               TEXT,
    state                   TEXT NOT NULL,
    started_at              TEXT NOT NULL,
    completed_at            TEXT,
    duration_ms             INTEGER,
    failure_code            TEXT,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_observability_events (
    event_id                TEXT PRIMARY KEY,
    trace_id                TEXT NOT NULL REFERENCES sovereign_trace_roots(trace_id),
    span_id                 TEXT,
    parent_span_id          TEXT,
    correlation_id          TEXT NOT NULL,
    causation_event_id      TEXT,
    event_category          TEXT NOT NULL,
    event_type              TEXT NOT NULL,
    severity                TEXT NOT NULL,
    entity_kind             TEXT,
    entity_id               TEXT,
    safe_summary            TEXT NOT NULL,
    safe_attributes_json    TEXT NOT NULL DEFAULT '{}',
    occurred_at             TEXT NOT NULL,
    recorded_at             TEXT NOT NULL,
    sequence_number         INTEGER NOT NULL,
    schema_version          TEXT NOT NULL DEFAULT '1.0',
    UNIQUE(trace_id, sequence_number)
);

CREATE TABLE IF NOT EXISTS sovereign_decision_traces (
    decision_trace_id       TEXT PRIMARY KEY,
    trace_id                TEXT NOT NULL REFERENCES sovereign_trace_roots(trace_id),
    decision_type           TEXT NOT NULL,
    decision_entity_id      TEXT NOT NULL,
    policy_versions_json    TEXT NOT NULL DEFAULT '{}',
    decision_result         TEXT NOT NULL,
    safe_summary            TEXT NOT NULL,
    human_action_required   INTEGER NOT NULL DEFAULT 0,
    superseded              INTEGER NOT NULL DEFAULT 0,
    expired                 INTEGER NOT NULL DEFAULT 0,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_decision_factors (
    factor_id               TEXT PRIMARY KEY,
    decision_trace_id       TEXT NOT NULL REFERENCES sovereign_decision_traces(decision_trace_id),
    trace_id                TEXT NOT NULL REFERENCES sovereign_trace_roots(trace_id),
    factor_category         TEXT NOT NULL,
    safe_description        TEXT NOT NULL,
    result                  TEXT NOT NULL,
    weight                  REAL NOT NULL DEFAULT 1.0,
    hard_constraint         INTEGER NOT NULL DEFAULT 0,
    evidence_confidence     TEXT NOT NULL DEFAULT 'measured'
);

CREATE TABLE IF NOT EXISTS sovereign_state_transitions (
    transition_id           TEXT PRIMARY KEY,
    trace_id                TEXT NOT NULL REFERENCES sovereign_trace_roots(trace_id),
    entity_kind             TEXT NOT NULL,
    entity_id               TEXT NOT NULL,
    from_state              TEXT NOT NULL,
    to_state                TEXT NOT NULL,
    transition_reason_code  TEXT NOT NULL,
    actor_kind              TEXT NOT NULL,
    occurred_at             TEXT NOT NULL,
    sequence_number         INTEGER NOT NULL,
    UNIQUE(entity_kind, entity_id, sequence_number)
);

CREATE TABLE IF NOT EXISTS sovereign_local_performance_metrics (
    performance_metric_id   TEXT PRIMARY KEY,
    trace_id                TEXT,
    span_id                 TEXT,
    metric_name             TEXT NOT NULL,
    metric_value            REAL,
    metric_unit             TEXT NOT NULL,
    confidence              TEXT NOT NULL,
    recorded_at             TEXT NOT NULL,
    expires_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_security_audit_events (
    audit_event_id          TEXT PRIMARY KEY,
    trace_id                TEXT,
    action_kind             TEXT NOT NULL,
    actor_kind              TEXT NOT NULL,
    entity_kind             TEXT NOT NULL,
    entity_id               TEXT NOT NULL,
    outcome                 TEXT NOT NULL,
    safe_reason_code        TEXT NOT NULL,
    occurred_at             TEXT NOT NULL,
    recorded_at             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_retention_policies (
    policy_id               TEXT PRIMARY KEY,
    task_history_days       INTEGER NOT NULL DEFAULT 90,
    security_audit_days     INTEGER NOT NULL DEFAULT 180,
    performance_metrics_days INTEGER NOT NULL DEFAULT 30,
    completed_events_days   INTEGER NOT NULL DEFAULT 90,
    failed_events_days      INTEGER NOT NULL DEFAULT 180,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_retention_runs (
    retention_run_id        TEXT PRIMARY KEY,
    status                  TEXT NOT NULL,
    deleted_trace_count     INTEGER NOT NULL DEFAULT 0,
    deleted_event_count     INTEGER NOT NULL DEFAULT 0,
    deleted_metric_count    INTEGER NOT NULL DEFAULT 0,
    preserved_active_count  INTEGER NOT NULL DEFAULT 0,
    started_at              TEXT NOT NULL,
    completed_at            TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_diagnostic_exports (
    export_id               TEXT PRIMARY KEY,
    format_version          TEXT NOT NULL DEFAULT '1.0',
    file_extension          TEXT NOT NULL DEFAULT '.sovdiagnostic',
    included_sections_json  TEXT NOT NULL DEFAULT '[]',
    manifest_sha256         TEXT NOT NULL,
    record_count            INTEGER NOT NULL DEFAULT 0,
    created_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_trace_roots_task ON sovereign_trace_roots(task_request_id, last_event_at);
CREATE INDEX IF NOT EXISTS idx_trace_spans_trace ON sovereign_trace_spans(trace_id, started_at);
CREATE INDEX IF NOT EXISTS idx_obs_events_trace ON sovereign_observability_events(trace_id, sequence_number);
CREATE INDEX IF NOT EXISTS idx_decision_traces_trace ON sovereign_decision_traces(trace_id, created_at);
CREATE INDEX IF NOT EXISTS idx_state_trans_trace ON sovereign_state_transitions(trace_id, sequence_number);
CREATE INDEX IF NOT EXISTS idx_perf_metrics_name ON sovereign_local_performance_metrics(metric_name, recorded_at);
CREATE INDEX IF NOT EXISTS idx_sec_audit_time ON sovereign_security_audit_events(occurred_at);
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


MIGRATION_V0022 = _MigrationDefinition()
