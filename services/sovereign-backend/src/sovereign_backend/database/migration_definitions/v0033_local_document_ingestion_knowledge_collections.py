"""
Migration v0033: local-document-ingestion-knowledge-collections — Step 61.
Additive. Creates knowledge collections, sources, revisions, normalized documents,
sections, tables, table rows, ingestion jobs, events, validations, exports, imports,
and policy versions. Never creates embeddings or vector indexes.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0033"]

VERSION = 33
NAME = "local-document-ingestion-knowledge-collections"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = (
    "Adds knowledge collections, local source registration, immutable revisions, "
    "normalized documents, sections, tables, ingestion jobs, validations, and export/import tables for Step 61."
)
AFFECTED_COMPONENTS = ["database", "knowledge", "ingestion"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_knowledge_collections (
    knowledge_collection_id     TEXT PRIMARY KEY,
    project_id                  TEXT,
    workspace_id                TEXT,
    name                        TEXT NOT NULL,
    description                 TEXT NOT NULL DEFAULT '',
    scope                       TEXT NOT NULL,
    status                      TEXT NOT NULL DEFAULT 'active',
    source_count                INTEGER NOT NULL DEFAULT 0,
    document_count              INTEGER NOT NULL DEFAULT 0,
    section_count               INTEGER NOT NULL DEFAULT 0,
    table_count                 INTEGER NOT NULL DEFAULT 0,
    total_normalized_characters INTEGER NOT NULL DEFAULT 0,
    revision                    INTEGER NOT NULL DEFAULT 1,
    created_at                  TEXT NOT NULL,
    updated_at                  TEXT NOT NULL,
    archived_at                 TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_knowledge_collection_settings (
    knowledge_collection_id     TEXT PRIMARY KEY,
    privacy_level               TEXT NOT NULL DEFAULT 'private',
    allow_external_transfer     INTEGER NOT NULL DEFAULT 0,
    retention_days              INTEGER NOT NULL DEFAULT 365,
    require_ingestion_review    INTEGER NOT NULL DEFAULT 1,
    revision                    INTEGER NOT NULL DEFAULT 1,
    updated_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_knowledge_sources (
    source_id                   TEXT PRIMARY KEY,
    knowledge_collection_id     TEXT NOT NULL,
    project_id                  TEXT,
    workspace_id                TEXT,
    source_type                 TEXT NOT NULL,
    safe_name                   TEXT NOT NULL,
    detected_format             TEXT NOT NULL,
    size_bytes                  INTEGER NOT NULL DEFAULT 0,
    source_digest               TEXT NOT NULL,
    active_revision_id          TEXT,
    status                      TEXT NOT NULL DEFAULT 'registered',
    duplicate_state             TEXT NOT NULL DEFAULT 'unique',
    sensitivity_label           TEXT NOT NULL DEFAULT 'internal',
    has_credentials             INTEGER NOT NULL DEFAULT 0,
    source_ref_token            TEXT,
    revision                    INTEGER NOT NULL DEFAULT 1,
    created_at                  TEXT NOT NULL,
    updated_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_knowledge_source_revisions (
    source_revision_id          TEXT PRIMARY KEY,
    source_id                   TEXT NOT NULL,
    knowledge_collection_id     TEXT NOT NULL,
    revision_number             INTEGER NOT NULL,
    source_digest               TEXT NOT NULL,
    normalized_digest           TEXT NOT NULL DEFAULT '',
    format                      TEXT NOT NULL,
    size_bytes                  INTEGER NOT NULL DEFAULT 0,
    validation_state            TEXT NOT NULL DEFAULT 'pending',
    ingestion_state             TEXT NOT NULL DEFAULT 'registered',
    normalization_version       TEXT NOT NULL DEFAULT '1.0.0',
    index_stale                 INTEGER NOT NULL DEFAULT 1,
    created_at                  TEXT NOT NULL,
    superseded_at               TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_normalized_documents (
    normalized_document_id      TEXT PRIMARY KEY,
    source_id                   TEXT NOT NULL,
    source_revision_id          TEXT NOT NULL,
    knowledge_collection_id     TEXT NOT NULL,
    format                      TEXT NOT NULL,
    title                       TEXT NOT NULL,
    author                      TEXT,
    language                    TEXT,
    created_at                  TEXT NOT NULL,
    modified_at                 TEXT,
    page_count                  INTEGER NOT NULL DEFAULT 0,
    worksheet_count             INTEGER NOT NULL DEFAULT 0,
    section_count               INTEGER NOT NULL DEFAULT 0,
    table_count                 INTEGER NOT NULL DEFAULT 0,
    normalized_character_count  INTEGER NOT NULL DEFAULT 0,
    normalization_version       TEXT NOT NULL,
    content_digest              TEXT NOT NULL,
    warnings_json               TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS sovereign_knowledge_sections (
    knowledge_section_id        TEXT PRIMARY KEY,
    normalized_document_id      TEXT NOT NULL,
    source_revision_id          TEXT NOT NULL,
    knowledge_collection_id     TEXT NOT NULL,
    parent_section_id           TEXT,
    section_index               INTEGER NOT NULL,
    section_type                TEXT NOT NULL,
    heading                     TEXT NOT NULL DEFAULT '',
    normalized_text             TEXT NOT NULL,
    source_locator_json         TEXT NOT NULL DEFAULT '{}',
    character_count             INTEGER NOT NULL DEFAULT 0,
    content_digest              TEXT NOT NULL,
    created_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_knowledge_tables (
    knowledge_table_id          TEXT PRIMARY KEY,
    normalized_document_id      TEXT NOT NULL,
    source_revision_id          TEXT NOT NULL,
    knowledge_collection_id     TEXT NOT NULL,
    section_id                  TEXT,
    table_index                 INTEGER NOT NULL,
    title                       TEXT NOT NULL DEFAULT '',
    column_headers_json         TEXT NOT NULL DEFAULT '[]',
    row_count                   INTEGER NOT NULL DEFAULT 0,
    column_count                INTEGER NOT NULL DEFAULT 0,
    preview_rows_json           TEXT NOT NULL DEFAULT '[]',
    source_locator_json         TEXT NOT NULL DEFAULT '{}',
    content_digest              TEXT NOT NULL,
    created_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_knowledge_table_rows (
    table_row_id                TEXT PRIMARY KEY,
    knowledge_table_id          TEXT NOT NULL,
    row_index                   INTEGER NOT NULL,
    cells_json                  TEXT NOT NULL DEFAULT '[]',
    has_formula                 INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS sovereign_ingestion_jobs (
    job_id                      TEXT PRIMARY KEY,
    knowledge_collection_id     TEXT NOT NULL,
    source_id                   TEXT NOT NULL,
    source_revision_id          TEXT NOT NULL,
    state                       TEXT NOT NULL DEFAULT 'created',
    current_stage               TEXT NOT NULL DEFAULT 'created',
    sections_extracted          INTEGER NOT NULL DEFAULT 0,
    tables_extracted            INTEGER NOT NULL DEFAULT 0,
    warnings_json               TEXT NOT NULL DEFAULT '[]',
    error_message               TEXT,
    cancel_requested            INTEGER NOT NULL DEFAULT 0,
    created_at                  TEXT NOT NULL,
    updated_at                  TEXT NOT NULL,
    completed_at                TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_ingestion_job_events (
    event_id                    TEXT PRIMARY KEY,
    job_id                      TEXT NOT NULL,
    state                       TEXT NOT NULL,
    stage                       TEXT NOT NULL,
    message                     TEXT NOT NULL DEFAULT '',
    created_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_ingestion_validations (
    validation_id               TEXT PRIMARY KEY,
    source_id                   TEXT NOT NULL,
    detected_format             TEXT NOT NULL,
    valid                       INTEGER NOT NULL DEFAULT 0,
    active_content_blocked      INTEGER NOT NULL DEFAULT 0,
    has_credentials             INTEGER NOT NULL DEFAULT 0,
    warnings_json               TEXT NOT NULL DEFAULT '[]',
    errors_json                 TEXT NOT NULL DEFAULT '[]',
    validated_at                TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_knowledge_exports (
    export_id                   TEXT PRIMARY KEY,
    knowledge_collection_id     TEXT NOT NULL,
    export_format               TEXT NOT NULL,
    source_count                INTEGER NOT NULL DEFAULT 0,
    section_count               INTEGER NOT NULL DEFAULT 0,
    table_count                 INTEGER NOT NULL DEFAULT 0,
    content_digest              TEXT NOT NULL,
    created_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_knowledge_imports (
    import_id                   TEXT PRIMARY KEY,
    knowledge_collection_id     TEXT NOT NULL,
    status                      TEXT NOT NULL DEFAULT 'previewed',
    source_count                INTEGER NOT NULL DEFAULT 0,
    content_digest              TEXT NOT NULL,
    created_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_knowledge_policy_versions (
    policy_version_id           TEXT PRIMARY KEY,
    version                     TEXT NOT NULL,
    created_at                  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_know_col_scope
    ON sovereign_knowledge_collections(scope, project_id, status);
CREATE INDEX IF NOT EXISTS idx_know_src_col
    ON sovereign_knowledge_sources(knowledge_collection_id, status);
CREATE INDEX IF NOT EXISTS idx_know_rev_src
    ON sovereign_knowledge_source_revisions(source_id, revision_number);
CREATE INDEX IF NOT EXISTS idx_know_sec_rev
    ON sovereign_knowledge_sections(source_revision_id, section_index);
CREATE INDEX IF NOT EXISTS idx_know_tbl_rev
    ON sovereign_knowledge_tables(source_revision_id, table_index);
CREATE INDEX IF NOT EXISTS idx_know_job_state
    ON sovereign_ingestion_jobs(state, knowledge_collection_id);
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


MIGRATION_V0033 = _MigrationDefinition()
