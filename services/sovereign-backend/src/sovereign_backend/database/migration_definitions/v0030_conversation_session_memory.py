"""
Migration v0030: conversation-session-memory — Step 58.
Additive. Creates strictly session-scoped conversation memory tables:
settings, items, item revisions, sources, candidates, summaries, summary revisions,
compactions, context snapshots, conflicts, exports, and policy versions.
Never creates long-term user memory, project memory, embeddings, or vector tables.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0030"]

VERSION = 30
NAME = "conversation-session-memory"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds private session-scoped conversation memory, summary, compaction, conflict, and export tables for Step 58."
AFFECTED_COMPONENTS = ["database", "memory"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_session_memory_settings (
    session_id              TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    workspace_id            TEXT,
    memory_mode             TEXT NOT NULL DEFAULT 'history-only',
    compaction_policy       TEXT NOT NULL DEFAULT 'manual',
    external_extraction     INTEGER NOT NULL DEFAULT 0,
    retention_days          INTEGER NOT NULL DEFAULT 30,
    archived                INTEGER NOT NULL DEFAULT 0,
    revision                INTEGER NOT NULL DEFAULT 1,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_session_memory_items (
    memory_item_id          TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    workspace_id            TEXT,
    session_id              TEXT NOT NULL,
    memory_type             TEXT NOT NULL,
    title                   TEXT NOT NULL,
    safe_summary            TEXT NOT NULL,
    structured_value_json   TEXT NOT NULL DEFAULT '{}',
    source_message_ids_json TEXT NOT NULL DEFAULT '[]',
    source_execution_ids_json TEXT NOT NULL DEFAULT '[]',
    source_artifact_ids_json TEXT NOT NULL DEFAULT '[]',
    confidence              TEXT NOT NULL DEFAULT 'medium',
    verification_state      TEXT NOT NULL DEFAULT 'user-stated',
    sensitivity_category    TEXT NOT NULL DEFAULT 'internal',
    status                  TEXT NOT NULL DEFAULT 'approved',
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL,
    expires_at              TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_session_memory_item_revisions (
    revision_id             TEXT PRIMARY KEY,
    memory_item_id          TEXT NOT NULL REFERENCES sovereign_session_memory_items(memory_item_id),
    revision                INTEGER NOT NULL,
    title                   TEXT NOT NULL,
    safe_summary            TEXT NOT NULL,
    structured_value_json   TEXT NOT NULL DEFAULT '{}',
    status                  TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_session_memory_sources (
    source_link_id          TEXT PRIMARY KEY,
    memory_item_id          TEXT NOT NULL REFERENCES sovereign_session_memory_items(memory_item_id),
    source_kind             TEXT NOT NULL,
    source_ref_id           TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_session_memory_candidates (
    candidate_id            TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    workspace_id            TEXT,
    session_id              TEXT NOT NULL,
    memory_type             TEXT NOT NULL,
    title                   TEXT NOT NULL,
    safe_summary            TEXT NOT NULL,
    structured_value_json   TEXT NOT NULL DEFAULT '{}',
    source_message_ids_json TEXT NOT NULL DEFAULT '[]',
    confidence              TEXT NOT NULL DEFAULT 'medium',
    verification_state      TEXT NOT NULL DEFAULT 'assistant-inferred',
    sensitivity_category    TEXT NOT NULL DEFAULT 'internal',
    status                  TEXT NOT NULL DEFAULT 'candidate',
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL,
    expires_at              TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_session_summaries (
    summary_id              TEXT PRIMARY KEY,
    session_id              TEXT NOT NULL,
    covered_message_start   INTEGER NOT NULL,
    covered_message_end     INTEGER NOT NULL,
    summary_text            TEXT NOT NULL,
    key_decisions_json      TEXT NOT NULL DEFAULT '[]',
    key_constraints_json    TEXT NOT NULL DEFAULT '[]',
    unresolved_questions_json TEXT NOT NULL DEFAULT '[]',
    active_action_items_json TEXT NOT NULL DEFAULT '[]',
    source_message_ids_json TEXT NOT NULL DEFAULT '[]',
    summarizer_kind         TEXT NOT NULL DEFAULT 'deterministic',
    summary_revision        INTEGER NOT NULL DEFAULT 1,
    superseded              INTEGER NOT NULL DEFAULT 0,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_session_summary_revisions (
    summary_revision_id     TEXT PRIMARY KEY,
    summary_id              TEXT NOT NULL REFERENCES sovereign_session_summaries(summary_id),
    summary_revision        INTEGER NOT NULL,
    summary_text            TEXT NOT NULL,
    source_digest           TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_session_compactions (
    compaction_id           TEXT PRIMARY KEY,
    session_id              TEXT NOT NULL,
    summary_id              TEXT NOT NULL REFERENCES sovereign_session_summaries(summary_id),
    covered_message_start   INTEGER NOT NULL,
    covered_message_end     INTEGER NOT NULL,
    preserved_recent_count  INTEGER NOT NULL DEFAULT 4,
    compaction_policy       TEXT NOT NULL DEFAULT 'manual',
    original_messages_kept  INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_session_context_snapshots (
    snapshot_id             TEXT PRIMARY KEY,
    session_id              TEXT NOT NULL,
    total_estimated_tokens  INTEGER NOT NULL,
    memory_tokens           INTEGER NOT NULL,
    summary_tokens          INTEGER NOT NULL,
    recent_history_tokens   INTEGER NOT NULL,
    selected_item_ids_json  TEXT NOT NULL DEFAULT '[]',
    excluded_reasons_json   TEXT NOT NULL DEFAULT '[]',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_session_memory_conflicts (
    conflict_id             TEXT PRIMARY KEY,
    session_id              TEXT NOT NULL,
    memory_item_ids_json    TEXT NOT NULL DEFAULT '[]',
    conflict_type           TEXT NOT NULL,
    safe_summary            TEXT NOT NULL,
    resolution_state        TEXT NOT NULL DEFAULT 'unresolved',
    winning_item_id         TEXT,
    created_at              TEXT NOT NULL,
    resolved_at             TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_session_memory_exports (
    export_id               TEXT PRIMARY KEY,
    session_id              TEXT NOT NULL,
    export_format           TEXT NOT NULL,
    item_count              INTEGER NOT NULL DEFAULT 0,
    summary_count           INTEGER NOT NULL DEFAULT 0,
    content_digest          TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_session_memory_policy_versions (
    policy_version_id       TEXT PRIMARY KEY,
    version                 TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_sess_mem_items_sid ON sovereign_session_memory_items(session_id, status);
CREATE INDEX IF NOT EXISTS idx_sess_mem_cands_sid ON sovereign_session_memory_candidates(session_id, status);
CREATE INDEX IF NOT EXISTS idx_sess_sum_sid ON sovereign_session_summaries(session_id, summary_revision);
CREATE INDEX IF NOT EXISTS idx_sess_conf_sid ON sovereign_session_memory_conflicts(session_id, resolution_state);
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


MIGRATION_V0030 = _MigrationDefinition()
