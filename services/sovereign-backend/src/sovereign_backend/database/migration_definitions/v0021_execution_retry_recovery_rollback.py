"""
Migration v0021: execution-retry-recovery-rollback — Step 49.
Additive. Creates normalized tables for execution runs, execution run steps,
execution attempts, bounded step outputs with supersession, human checkpoints,
recovery checkpoints, retry decisions, fallback transitions, rollbacks, and
rollback actions.
Never stores credentials, raw external HTTP payloads, or hidden chain-of-thought.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0021"]

VERSION = 21
NAME = "execution-retry-recovery-rollback"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds plan execution runtime, retry, fallback, recovery checkpoint, and rollback tables for Step 49."
AFFECTED_COMPONENTS = ["database", "execution"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_execution_runs (
    execution_run_id        TEXT PRIMARY KEY,
    plan_id                 TEXT NOT NULL,
    plan_revision           INTEGER NOT NULL,
    state                   TEXT NOT NULL,
    total_steps             INTEGER NOT NULL DEFAULT 0,
    completed_steps         INTEGER NOT NULL DEFAULT 0,
    total_retries           INTEGER NOT NULL DEFAULT 0,
    max_retries_per_run     INTEGER NOT NULL DEFAULT 5,
    total_output_bytes      INTEGER NOT NULL DEFAULT 0,
    current_step_id         TEXT,
    error_code              TEXT,
    error_message           TEXT,
    interrupted_reason      TEXT,
    outcome_unknown_warning INTEGER NOT NULL DEFAULT 0,
    created_at              TEXT NOT NULL,
    started_at              TEXT,
    completed_at            TEXT,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_execution_run_steps (
    execution_step_id       TEXT PRIMARY KEY,
    execution_run_id        TEXT NOT NULL REFERENCES sovereign_execution_runs(execution_run_id),
    plan_step_id            TEXT NOT NULL,
    step_order              INTEGER NOT NULL,
    execution_kind          TEXT NOT NULL,
    agent_id                TEXT NOT NULL,
    skill_id                TEXT NOT NULL,
    selection_decision_id   TEXT NOT NULL,
    authorization_grant_id  TEXT NOT NULL,
    state                   TEXT NOT NULL,
    result_state            TEXT,
    current_target_kind     TEXT,
    current_target_id       TEXT,
    attempt_count           INTEGER NOT NULL DEFAULT 0,
    retry_count             INTEGER NOT NULL DEFAULT 0,
    fallback_count          INTEGER NOT NULL DEFAULT 0,
    active_output_id        TEXT,
    error_code              TEXT,
    error_message           TEXT,
    started_at              TEXT,
    completed_at            TEXT,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_execution_attempts (
    attempt_id              TEXT PRIMARY KEY,
    execution_run_id        TEXT NOT NULL REFERENCES sovereign_execution_runs(execution_run_id),
    execution_step_id       TEXT NOT NULL REFERENCES sovereign_execution_run_steps(execution_step_id),
    attempt_number          INTEGER NOT NULL,
    target_kind             TEXT NOT NULL,
    target_id               TEXT NOT NULL,
    provider_id             TEXT,
    model_id                TEXT,
    status                  TEXT NOT NULL,
    failure_category        TEXT,
    retryable               INTEGER NOT NULL DEFAULT 0,
    duration_ms             INTEGER NOT NULL DEFAULT 0,
    error_code              TEXT,
    error_message           TEXT,
    started_at              TEXT NOT NULL,
    completed_at            TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_execution_step_outputs (
    output_id               TEXT PRIMARY KEY,
    execution_run_id        TEXT NOT NULL REFERENCES sovereign_execution_runs(execution_run_id),
    execution_step_id       TEXT NOT NULL REFERENCES sovereign_execution_run_steps(execution_step_id),
    plan_step_id            TEXT NOT NULL,
    output_index            INTEGER NOT NULL,
    content_type            TEXT NOT NULL DEFAULT 'text/plain',
    content_text            TEXT NOT NULL,
    byte_size               INTEGER NOT NULL,
    content_sha256          TEXT NOT NULL,
    is_active               INTEGER NOT NULL DEFAULT 1,
    superseded_by_output_id TEXT,
    rolled_back             INTEGER NOT NULL DEFAULT 0,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_execution_human_checkpoints (
    checkpoint_id           TEXT PRIMARY KEY,
    execution_run_id        TEXT NOT NULL REFERENCES sovereign_execution_runs(execution_run_id),
    execution_step_id       TEXT NOT NULL REFERENCES sovereign_execution_run_steps(execution_step_id),
    plan_step_id            TEXT NOT NULL,
    status                  TEXT NOT NULL,
    prompt_summary          TEXT NOT NULL,
    decision_note           TEXT,
    decided_by              TEXT,
    created_at              TEXT NOT NULL,
    decided_at              TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_execution_recovery_checkpoints (
    recovery_checkpoint_id  TEXT PRIMARY KEY,
    execution_run_id        TEXT NOT NULL REFERENCES sovereign_execution_runs(execution_run_id),
    last_completed_step_id  TEXT,
    next_plan_step_id       TEXT,
    run_state_snapshot_json TEXT NOT NULL DEFAULT '{}',
    step_states_json        TEXT NOT NULL DEFAULT '[]',
    outcome_unknown_flag    INTEGER NOT NULL DEFAULT 0,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_execution_retry_decisions (
    retry_decision_id       TEXT PRIMARY KEY,
    execution_run_id        TEXT NOT NULL REFERENCES sovereign_execution_runs(execution_run_id),
    execution_step_id       TEXT NOT NULL REFERENCES sovereign_execution_run_steps(execution_step_id),
    attempt_number          INTEGER NOT NULL,
    failure_category        TEXT NOT NULL,
    should_retry            INTEGER NOT NULL,
    backoff_ms              INTEGER NOT NULL DEFAULT 0,
    reason                  TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_execution_fallback_transitions (
    transition_id           TEXT PRIMARY KEY,
    execution_run_id        TEXT NOT NULL REFERENCES sovereign_execution_runs(execution_run_id),
    execution_step_id       TEXT NOT NULL REFERENCES sovereign_execution_run_steps(execution_step_id),
    from_target_kind        TEXT NOT NULL,
    from_target_id          TEXT NOT NULL,
    to_target_kind          TEXT NOT NULL,
    to_target_id            TEXT NOT NULL,
    reason                  TEXT NOT NULL,
    approved                INTEGER NOT NULL DEFAULT 0,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_execution_rollbacks (
    rollback_id             TEXT PRIMARY KEY,
    execution_run_id        TEXT NOT NULL REFERENCES sovereign_execution_runs(execution_run_id),
    scope                   TEXT NOT NULL,
    target_step_id          TEXT,
    reason                  TEXT NOT NULL,
    status                  TEXT NOT NULL,
    superseded_output_count INTEGER NOT NULL DEFAULT 0,
    created_at              TEXT NOT NULL,
    completed_at            TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_execution_rollback_actions (
    action_id               TEXT PRIMARY KEY,
    rollback_id             TEXT NOT NULL REFERENCES sovereign_execution_rollbacks(rollback_id),
    execution_run_id        TEXT NOT NULL REFERENCES sovereign_execution_runs(execution_run_id),
    action_kind             TEXT NOT NULL,
    target_id               TEXT NOT NULL,
    status                  TEXT NOT NULL,
    detail                  TEXT NOT NULL DEFAULT '',
    created_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_exec_runs_plan ON sovereign_execution_runs(plan_id, created_at);
CREATE INDEX IF NOT EXISTS idx_exec_steps_run ON sovereign_execution_run_steps(execution_run_id, step_order);
CREATE INDEX IF NOT EXISTS idx_exec_attempts_step ON sovereign_execution_attempts(execution_step_id, attempt_number);
CREATE INDEX IF NOT EXISTS idx_exec_outputs_run ON sovereign_execution_step_outputs(execution_run_id, is_active);
CREATE INDEX IF NOT EXISTS idx_exec_checkpoints_run ON sovereign_execution_human_checkpoints(execution_run_id, status);
CREATE INDEX IF NOT EXISTS idx_exec_recovery_run ON sovereign_execution_recovery_checkpoints(execution_run_id, created_at);
CREATE INDEX IF NOT EXISTS idx_exec_rollbacks_run ON sovereign_execution_rollbacks(execution_run_id, created_at);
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


MIGRATION_V0021 = _MigrationDefinition()
