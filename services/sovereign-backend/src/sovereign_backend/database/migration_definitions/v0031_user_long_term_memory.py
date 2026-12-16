"""
Migration v0031: user-long-term-memory — Step 59.
Additive. Creates strictly user-controlled cross-session long-term memory tables:
settings, items, item revisions, sources, promotions, conflicts, use records,
exports, imports, and policy versions.
Never alters Step 26 user_profile/preferences, never creates project/workspace memory,
document ingestion, embeddings, or vector tables.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0031"]

VERSION = 31
NAME = "user-long-term-memory"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = (
    "Adds user-controlled cross-session long-term memory, promotion, conflict, "
    "use-record, export, import, and policy version tables for Step 59."
)
AFFECTED_COMPONENTS = ["database", "memory"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_long_term_memory_settings (
    user_profile_id         TEXT PRIMARY KEY,
    enabled                 INTEGER NOT NULL DEFAULT 1,
    automatic_context_use   INTEGER NOT NULL DEFAULT 0,
    suggestion_enabled      INTEGER NOT NULL DEFAULT 1,
    default_budget_ratio    REAL NOT NULL DEFAULT 0.15,
    max_budget_ratio        REAL NOT NULL DEFAULT 0.25,
    default_expiration      TEXT NOT NULL DEFAULT 'never',
    revision                INTEGER NOT NULL DEFAULT 1,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_long_term_memory_items (
    long_term_memory_id     TEXT PRIMARY KEY,
    user_profile_id         TEXT NOT NULL,
    category                TEXT NOT NULL,
    scope                   TEXT NOT NULL DEFAULT 'global',
    scope_target            TEXT,
    title                   TEXT NOT NULL,
    statement               TEXT NOT NULL,
    structured_value_json   TEXT NOT NULL DEFAULT '{}',
    source_type             TEXT NOT NULL,
    confidence              TEXT NOT NULL DEFAULT 'medium',
    verification_state      TEXT NOT NULL DEFAULT 'user-approved',
    sensitivity_category    TEXT NOT NULL DEFAULT 'internal',
    context_eligibility     TEXT NOT NULL DEFAULT 'automatic',
    priority                INTEGER NOT NULL DEFAULT 3,
    status                  TEXT NOT NULL DEFAULT 'active',
    revision                INTEGER NOT NULL DEFAULT 1,
    expiration_policy       TEXT NOT NULL DEFAULT 'never',
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL,
    last_used_at            TEXT,
    expires_at              TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_long_term_memory_item_revisions (
    revision_id             TEXT PRIMARY KEY,
    long_term_memory_id     TEXT NOT NULL,
    revision                INTEGER NOT NULL,
    title                   TEXT NOT NULL,
    statement               TEXT NOT NULL,
    structured_value_json   TEXT NOT NULL DEFAULT '{}',
    scope                   TEXT NOT NULL DEFAULT 'global',
    scope_target            TEXT,
    confidence              TEXT NOT NULL,
    verification_state      TEXT NOT NULL,
    sensitivity_category    TEXT NOT NULL,
    context_eligibility     TEXT NOT NULL,
    priority                INTEGER NOT NULL,
    status                  TEXT NOT NULL,
    expiration_policy       TEXT NOT NULL,
    expires_at              TEXT,
    change_reason           TEXT NOT NULL DEFAULT '',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_long_term_memory_sources (
    source_id               TEXT PRIMARY KEY,
    long_term_memory_id     TEXT NOT NULL,
    source_type             TEXT NOT NULL,
    source_session_id       TEXT,
    source_session_item_id  TEXT,
    source_import_id        TEXT,
    note                    TEXT NOT NULL DEFAULT '',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_long_term_memory_promotions (
    promotion_id            TEXT PRIMARY KEY,
    user_profile_id         TEXT NOT NULL,
    source_session_id       TEXT NOT NULL,
    source_session_item_id  TEXT NOT NULL,
    long_term_memory_id     TEXT,
    status                  TEXT NOT NULL DEFAULT 'pending',
    proposed_category       TEXT NOT NULL,
    proposed_scope          TEXT NOT NULL DEFAULT 'global',
    proposed_scope_target   TEXT,
    proposed_title          TEXT NOT NULL,
    proposed_statement      TEXT NOT NULL,
    sensitivity_category    TEXT NOT NULL,
    rejection_reason        TEXT,
    created_at              TEXT NOT NULL,
    decided_at              TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_long_term_memory_conflicts (
    conflict_id             TEXT PRIMARY KEY,
    user_profile_id         TEXT NOT NULL,
    memory_item_a_id        TEXT NOT NULL,
    memory_item_b_id        TEXT NOT NULL,
    conflict_type           TEXT NOT NULL,
    reason                  TEXT NOT NULL,
    resolution_state        TEXT NOT NULL DEFAULT 'open',
    winning_memory_id       TEXT,
    resolution_note         TEXT,
    created_at              TEXT NOT NULL,
    resolved_at             TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_long_term_memory_use_records (
    use_record_id           TEXT PRIMARY KEY,
    user_profile_id         TEXT NOT NULL,
    session_id              TEXT NOT NULL,
    execution_id            TEXT,
    long_term_memory_id     TEXT NOT NULL,
    memory_revision         INTEGER NOT NULL,
    selection_reason        TEXT NOT NULL,
    estimated_tokens        INTEGER NOT NULL DEFAULT 0,
    included                INTEGER NOT NULL DEFAULT 1,
    excluded_reason         TEXT,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_long_term_memory_exports (
    export_id               TEXT PRIMARY KEY,
    user_profile_id         TEXT NOT NULL,
    export_format           TEXT NOT NULL,
    item_count              INTEGER NOT NULL DEFAULT 0,
    content_digest          TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_long_term_memory_imports (
    import_id               TEXT PRIMARY KEY,
    user_profile_id         TEXT NOT NULL,
    import_format           TEXT NOT NULL,
    total_candidates        INTEGER NOT NULL DEFAULT 0,
    imported_count          INTEGER NOT NULL DEFAULT 0,
    skipped_count           INTEGER NOT NULL DEFAULT 0,
    blocked_count           INTEGER NOT NULL DEFAULT 0,
    content_digest          TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_long_term_memory_policy_versions (
    policy_version_id       TEXT PRIMARY KEY,
    version                 TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ltm_items_profile_status
    ON sovereign_long_term_memory_items(user_profile_id, status);
CREATE INDEX IF NOT EXISTS idx_ltm_items_category
    ON sovereign_long_term_memory_items(user_profile_id, category, status);
CREATE INDEX IF NOT EXISTS idx_ltm_revisions_item
    ON sovereign_long_term_memory_item_revisions(long_term_memory_id, revision);
CREATE INDEX IF NOT EXISTS idx_ltm_promotions_profile
    ON sovereign_long_term_memory_promotions(user_profile_id, status);
CREATE INDEX IF NOT EXISTS idx_ltm_conflicts_profile
    ON sovereign_long_term_memory_conflicts(user_profile_id, resolution_state);
CREATE INDEX IF NOT EXISTS idx_ltm_use_records_session
    ON sovereign_long_term_memory_use_records(session_id, created_at);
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


MIGRATION_V0031 = _MigrationDefinition()
