"""
Migration v0032: project-workspace-memory — Step 60.
Additive. Creates strictly project-, workspace-, and repository-scoped memory tables:
settings, items, item revisions, sources, promotions, architecture decisions,
conflicts, staleness checks, use records, exports, imports, and policy versions.
Never creates document-chunk, embedding, or vector tables.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0032"]

VERSION = 32
NAME = "project-workspace-memory"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = (
    "Adds project-, workspace-, and repository-scoped memory, architecture decisions, "
    "staleness checks, conflicts, promotions, use records, export/import, and policy version tables for Step 60."
)
AFFECTED_COMPONENTS = ["database", "memory", "projects"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_project_memory_settings (
    project_id              TEXT PRIMARY KEY,
    enabled                 INTEGER NOT NULL DEFAULT 1,
    automatic_context_use   INTEGER NOT NULL DEFAULT 1,
    project_budget_ratio    REAL NOT NULL DEFAULT 0.20,
    combined_budget_ratio   REAL NOT NULL DEFAULT 0.30,
    archived                INTEGER NOT NULL DEFAULT 0,
    revision                INTEGER NOT NULL DEFAULT 1,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_project_memory_items (
    project_memory_id       TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    scope_type              TEXT NOT NULL DEFAULT 'project',
    workspace_id            TEXT,
    repository_id           TEXT,
    category                TEXT NOT NULL,
    title                   TEXT NOT NULL,
    safe_summary            TEXT NOT NULL,
    structured_value_json   TEXT NOT NULL DEFAULT '{}',
    source_type             TEXT NOT NULL,
    source_references_json  TEXT NOT NULL DEFAULT '[]',
    priority                INTEGER NOT NULL DEFAULT 3,
    context_eligibility     TEXT NOT NULL DEFAULT 'task-matched',
    verification_state      TEXT NOT NULL DEFAULT 'user-approved',
    confidence              TEXT NOT NULL DEFAULT 'medium',
    staleness_state         TEXT NOT NULL DEFAULT 'current',
    status                  TEXT NOT NULL DEFAULT 'active',
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL,
    expires_at              TEXT,
    last_used_at            TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_project_memory_item_revisions (
    revision_id             TEXT PRIMARY KEY,
    project_memory_id       TEXT NOT NULL,
    project_id              TEXT NOT NULL,
    revision                INTEGER NOT NULL,
    title                   TEXT NOT NULL,
    safe_summary            TEXT NOT NULL,
    structured_value_json   TEXT NOT NULL DEFAULT '{}',
    priority                INTEGER NOT NULL,
    context_eligibility     TEXT NOT NULL,
    verification_state      TEXT NOT NULL,
    confidence              TEXT NOT NULL,
    staleness_state         TEXT NOT NULL,
    status                  TEXT NOT NULL,
    expires_at              TEXT,
    change_reason           TEXT NOT NULL DEFAULT '',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_project_memory_sources (
    source_id               TEXT PRIMARY KEY,
    project_memory_id       TEXT NOT NULL,
    project_id              TEXT NOT NULL,
    source_type             TEXT NOT NULL,
    source_session_id       TEXT,
    source_session_item_id  TEXT,
    source_execution_id     TEXT,
    source_repository_id    TEXT,
    source_artifact_id      TEXT,
    source_import_id        TEXT,
    note                    TEXT NOT NULL DEFAULT '',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_project_memory_promotions (
    promotion_id            TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    scope_type              TEXT NOT NULL DEFAULT 'project',
    workspace_id            TEXT,
    repository_id           TEXT,
    source_session_id       TEXT NOT NULL,
    source_session_item_id  TEXT NOT NULL,
    project_memory_id       TEXT,
    status                  TEXT NOT NULL DEFAULT 'pending',
    proposed_category       TEXT NOT NULL,
    proposed_title          TEXT NOT NULL,
    proposed_summary        TEXT NOT NULL,
    rejection_reason        TEXT,
    created_at              TEXT NOT NULL,
    decided_at              TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_project_architecture_decisions (
    decision_id             TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    scope_type              TEXT NOT NULL DEFAULT 'project',
    workspace_id            TEXT,
    repository_id           TEXT,
    title                   TEXT NOT NULL,
    status                  TEXT NOT NULL DEFAULT 'proposed',
    context                 TEXT NOT NULL,
    decision                TEXT NOT NULL,
    consequences            TEXT NOT NULL DEFAULT '',
    alternatives_json       TEXT NOT NULL DEFAULT '[]',
    related_artifacts_json  TEXT NOT NULL DEFAULT '[]',
    related_repositories_json TEXT NOT NULL DEFAULT '[]',
    approved_by_user        INTEGER NOT NULL DEFAULT 0,
    effective_at            TEXT,
    superseded_by           TEXT,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_project_memory_conflicts (
    conflict_id             TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    memory_item_a_id        TEXT NOT NULL,
    memory_item_b_id        TEXT,
    user_memory_item_id     TEXT,
    conflict_type           TEXT NOT NULL,
    reason                  TEXT NOT NULL,
    resolution_state        TEXT NOT NULL DEFAULT 'open',
    winning_memory_id       TEXT,
    resolution_note         TEXT,
    created_at              TEXT NOT NULL,
    resolved_at             TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_project_memory_staleness_checks (
    check_id                TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    project_memory_id       TEXT NOT NULL,
    previous_state          TEXT NOT NULL,
    new_state               TEXT NOT NULL,
    reason                  TEXT NOT NULL,
    referenced_repo_rev     TEXT,
    current_repo_rev        TEXT,
    referenced_artifact_rev TEXT,
    current_artifact_rev    TEXT,
    checked_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_project_memory_use_records (
    project_memory_use_id   TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    project_memory_id       TEXT NOT NULL,
    task_request_id         TEXT,
    session_id              TEXT,
    agent_id                TEXT,
    skill_id                TEXT,
    selection_reason        TEXT NOT NULL,
    staleness_state         TEXT NOT NULL,
    token_estimate          INTEGER NOT NULL DEFAULT 0,
    included                INTEGER NOT NULL DEFAULT 1,
    excluded_reason         TEXT,
    used_at                 TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_project_memory_exports (
    export_id               TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    export_format           TEXT NOT NULL,
    item_count              INTEGER NOT NULL DEFAULT 0,
    decision_count          INTEGER NOT NULL DEFAULT 0,
    content_digest          TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_project_memory_imports (
    import_id               TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    import_format           TEXT NOT NULL,
    total_candidates        INTEGER NOT NULL DEFAULT 0,
    imported_count          INTEGER NOT NULL DEFAULT 0,
    skipped_count           INTEGER NOT NULL DEFAULT 0,
    blocked_count           INTEGER NOT NULL DEFAULT 0,
    content_digest          TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_project_memory_policy_versions (
    policy_version_id       TEXT PRIMARY KEY,
    version                 TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_proj_mem_items_proj
    ON sovereign_project_memory_items(project_id, status, category);
CREATE INDEX IF NOT EXISTS idx_proj_mem_items_ws
    ON sovereign_project_memory_items(project_id, workspace_id, repository_id);
CREATE INDEX IF NOT EXISTS idx_proj_mem_revs_item
    ON sovereign_project_memory_item_revisions(project_memory_id, revision);
CREATE INDEX IF NOT EXISTS idx_proj_mem_promos_proj
    ON sovereign_project_memory_promotions(project_id, status);
CREATE INDEX IF NOT EXISTS idx_proj_mem_adrs_proj
    ON sovereign_project_architecture_decisions(project_id, status);
CREATE INDEX IF NOT EXISTS idx_proj_mem_confs_proj
    ON sovereign_project_memory_conflicts(project_id, resolution_state);
CREATE INDEX IF NOT EXISTS idx_proj_mem_use_proj
    ON sovereign_project_memory_use_records(project_id, session_id, used_at);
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


MIGRATION_V0032 = _MigrationDefinition()
