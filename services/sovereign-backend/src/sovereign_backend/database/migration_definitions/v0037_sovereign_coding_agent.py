"""
Migration v0037: sovereign-coding-agent — Step 65.
Additive. Creates Sovereign Coding Agent settings, tasks, repository bindings,
plans, plan revisions, change sets, change items, test plans, test runs,
reviews, completion reports, evaluations, and policy versions.
Never duplicates Step 52 proposals, Step 53 executions, or Step 54 Git operations.
Never stores raw credentials, private local paths, or hidden reasoning.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0037"]

VERSION = 37
NAME = "sovereign-coding-agent"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = (
    "Adds Sovereign Coding Agent settings, tasks, repository bindings, plans, "
    "plan revisions, change sets, change items, test plans, test runs, reviews, "
    "completion reports, evaluations, and policy versions for Step 65."
)
AFFECTED_COMPONENTS = ["database", "agents", "coding_agent"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_coding_agent_settings (
    settings_id                     TEXT PRIMARY KEY,
    enabled                         INTEGER NOT NULL DEFAULT 0,
    prefer_local_models             INTEGER NOT NULL DEFAULT 1,
    allow_external_with_approval    INTEGER NOT NULL DEFAULT 0,
    max_files_to_modify             INTEGER NOT NULL DEFAULT 20,
    max_files_to_create             INTEGER NOT NULL DEFAULT 20,
    max_files_to_quarantine         INTEGER NOT NULL DEFAULT 5,
    max_total_diff_lines            INTEGER NOT NULL DEFAULT 2000,
    max_execution_minutes           INTEGER NOT NULL DEFAULT 30,
    max_test_minutes                INTEGER NOT NULL DEFAULT 30,
    max_repair_cycles               INTEGER NOT NULL DEFAULT 2,
    require_independent_review_high INTEGER NOT NULL DEFAULT 1,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_coding_tasks (
    task_id                         TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    workspace_id                    TEXT NOT NULL,
    workspace_root_id               TEXT NOT NULL,
    repository_id                   TEXT NOT NULL,
    task_type                       TEXT NOT NULL,
    risk_category                   TEXT NOT NULL DEFAULT 'moderate',
    objective                       TEXT NOT NULL,
    state                           TEXT NOT NULL DEFAULT 'draft',
    baseline_json                   TEXT NOT NULL DEFAULT '{}',
    instructions_json               TEXT NOT NULL DEFAULT '[]',
    architecture_json               TEXT NOT NULL DEFAULT '{}',
    change_budget_json              TEXT NOT NULL DEFAULT '{}',
    active_plan_id                  TEXT,
    active_change_set_id            TEXT,
    retry_count                     INTEGER NOT NULL DEFAULT 0,
    warnings_json                   TEXT NOT NULL DEFAULT '[]',
    limitations_json                TEXT NOT NULL DEFAULT '[]',
    rollback_note                   TEXT NOT NULL DEFAULT '',
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_coding_repository_bindings (
    binding_id                      TEXT PRIMARY KEY,
    task_id                         TEXT NOT NULL,
    project_id                      TEXT NOT NULL,
    workspace_id                    TEXT NOT NULL,
    workspace_root_id               TEXT NOT NULL,
    repository_id                   TEXT NOT NULL,
    repository_head                 TEXT NOT NULL,
    repository_branch               TEXT NOT NULL,
    repository_status_revision      TEXT NOT NULL,
    detached_head                   INTEGER NOT NULL DEFAULT 0,
    conflicted                      INTEGER NOT NULL DEFAULT 0,
    in_progress_op                  TEXT,
    validated_at                    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_coding_plans (
    plan_id                         TEXT PRIMARY KEY,
    task_id                         TEXT NOT NULL,
    current_revision                INTEGER NOT NULL DEFAULT 1,
    status                          TEXT NOT NULL DEFAULT 'awaiting-plan-approval',
    decision_reason                 TEXT,
    decided_at                      TEXT,
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_coding_plan_revisions (
    revision_id                     TEXT PRIMARY KEY,
    plan_id                         TEXT NOT NULL,
    task_id                         TEXT NOT NULL,
    revision_number                 INTEGER NOT NULL,
    objective                       TEXT NOT NULL,
    assumptions_json                TEXT NOT NULL DEFAULT '[]',
    affected_components_json        TEXT NOT NULL DEFAULT '[]',
    files_to_read_json              TEXT NOT NULL DEFAULT '[]',
    files_to_modify_json            TEXT NOT NULL DEFAULT '[]',
    files_to_create_json            TEXT NOT NULL DEFAULT '[]',
    files_to_quarantine_json        TEXT NOT NULL DEFAULT '[]',
    architecture_impact             TEXT NOT NULL DEFAULT '',
    data_impact                     TEXT NOT NULL DEFAULT '',
    security_impact                 TEXT NOT NULL DEFAULT '',
    ui_impact                       TEXT NOT NULL DEFAULT '',
    dependency_impact               TEXT NOT NULL DEFAULT '',
    tests_json                      TEXT NOT NULL DEFAULT '[]',
    rollback_plan                   TEXT NOT NULL DEFAULT '',
    stop_conditions_json            TEXT NOT NULL DEFAULT '[]',
    cited_instructions_json         TEXT NOT NULL DEFAULT '[]',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_coding_change_sets (
    change_set_id                   TEXT PRIMARY KEY,
    task_id                         TEXT NOT NULL,
    plan_id                         TEXT NOT NULL,
    plan_revision                   INTEGER NOT NULL,
    status                          TEXT NOT NULL DEFAULT 'awaiting-change-approval',
    total_diff_lines                INTEGER NOT NULL DEFAULT 0,
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_coding_change_items (
    change_id                       TEXT PRIMARY KEY,
    change_set_id                   TEXT NOT NULL,
    task_id                         TEXT NOT NULL,
    relative_path                   TEXT NOT NULL,
    operation                       TEXT NOT NULL,
    current_revision                TEXT NOT NULL,
    proposed_revision               TEXT NOT NULL,
    diff_text                       TEXT NOT NULL,
    diff_lines                      INTEGER NOT NULL DEFAULT 0,
    reason                          TEXT NOT NULL,
    risk_category                   TEXT NOT NULL DEFAULT 'moderate',
    related_tests_json              TEXT NOT NULL DEFAULT '[]',
    step52_proposal_id              TEXT,
    status                          TEXT NOT NULL DEFAULT 'pending_approval',
    decision_reason                 TEXT,
    decided_at                      TEXT,
    applied_at                      TEXT,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_coding_test_plans (
    test_plan_id                    TEXT PRIMARY KEY,
    task_id                         TEXT NOT NULL,
    categories_json                 TEXT NOT NULL DEFAULT '[]',
    command_profiles_json           TEXT NOT NULL DEFAULT '[]',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_coding_test_runs (
    test_run_id                     TEXT PRIMARY KEY,
    task_id                         TEXT NOT NULL,
    test_plan_id                    TEXT,
    command_profile                 TEXT NOT NULL,
    sandbox_backend                 TEXT NOT NULL,
    test_type                       TEXT NOT NULL,
    state                           TEXT NOT NULL,
    duration_ms                     INTEGER NOT NULL DEFAULT 0,
    passed_count                    INTEGER NOT NULL DEFAULT 0,
    failed_count                    INTEGER NOT NULL DEFAULT 0,
    skipped_count                   INTEGER NOT NULL DEFAULT 0,
    pre_existing_failures           INTEGER NOT NULL DEFAULT 0,
    introduced_failures             INTEGER NOT NULL DEFAULT 0,
    output_truncated                INTEGER NOT NULL DEFAULT 0,
    cleanup_state                   TEXT NOT NULL DEFAULT 'cleaned',
    retry_count                     INTEGER NOT NULL DEFAULT 0,
    summary                         TEXT NOT NULL DEFAULT '',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_coding_reviews (
    review_id                       TEXT PRIMARY KEY,
    task_id                         TEXT NOT NULL,
    review_kind                     TEXT NOT NULL,
    checklist_json                  TEXT NOT NULL DEFAULT '{}',
    uncertainty_notes_json          TEXT NOT NULL DEFAULT '[]',
    independent_package_json        TEXT,
    self_approved                   INTEGER NOT NULL DEFAULT 0,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_coding_completion_reports (
    report_id                       TEXT PRIMARY KEY,
    task_id                         TEXT NOT NULL,
    summary                         TEXT NOT NULL,
    changed_files_json              TEXT NOT NULL DEFAULT '[]',
    test_run_ids_json               TEXT NOT NULL DEFAULT '[]',
    git_proposals_json              TEXT NOT NULL DEFAULT '[]',
    warnings_json                   TEXT NOT NULL DEFAULT '[]',
    limitations_json                TEXT NOT NULL DEFAULT '[]',
    rollback_note                   TEXT NOT NULL DEFAULT '',
    state                           TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_coding_evaluations (
    evaluation_id                   TEXT PRIMARY KEY,
    suite_name                      TEXT NOT NULL,
    agent_version                   TEXT NOT NULL,
    total_cases                     INTEGER NOT NULL DEFAULT 0,
    passed_cases                    INTEGER NOT NULL DEFAULT 0,
    failed_cases                    INTEGER NOT NULL DEFAULT 0,
    metrics_json                    TEXT NOT NULL DEFAULT '{}',
    status                          TEXT NOT NULL DEFAULT 'completed',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_coding_policy_versions (
    policy_version_id               TEXT PRIMARY KEY,
    version_tag                     TEXT NOT NULL,
    excluded_capabilities_json      TEXT NOT NULL,
    risk_matrix_json                TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_coding_tasks_project
    ON sovereign_coding_tasks(project_id, workspace_id, state);
CREATE INDEX IF NOT EXISTS idx_coding_changes_task
    ON sovereign_coding_change_items(task_id, status);
CREATE INDEX IF NOT EXISTS idx_coding_tests_task
    ON sovereign_coding_test_runs(task_id, state);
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


MIGRATION_V0037 = _MigrationDefinition()
