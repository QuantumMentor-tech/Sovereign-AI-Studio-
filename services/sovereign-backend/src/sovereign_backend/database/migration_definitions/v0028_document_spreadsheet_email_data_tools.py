"""
Migration v0028: document-spreadsheet-email-data-tools — Step 56.
Additive. Creates normalized tables for format capabilities, adapter versions,
document/spreadsheet/email metadata records, local email drafts, data profiles,
validation runs, transformation proposals, export proposals, and policy versions.
Never stores raw private paths, mailbox credentials, or full imported document bodies.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0028"]

VERSION = 28
NAME = "document-spreadsheet-email-data-tools"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds productivity format capability, document/spreadsheet/email/data metadata, draft, and transformation proposal tables for Step 56."
AFFECTED_COMPONENTS = ["database", "productivity_tools"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_format_capabilities (
    format_id               TEXT PRIMARY KEY,
    category                TEXT NOT NULL,
    capability_state        TEXT NOT NULL,
    parser_name             TEXT NOT NULL,
    supports_read           INTEGER NOT NULL DEFAULT 0,
    supports_write_proposal INTEGER NOT NULL DEFAULT 0,
    policy_version          TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_format_adapter_versions (
    adapter_id              TEXT PRIMARY KEY,
    format_id               TEXT NOT NULL REFERENCES sovereign_format_capabilities(format_id),
    version                 TEXT NOT NULL,
    availability            TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_document_records (
    document_id             TEXT PRIMARY KEY,
    workspace_root_id       TEXT NOT NULL,
    safe_filename           TEXT NOT NULL,
    declared_format         TEXT NOT NULL,
    detected_format         TEXT NOT NULL,
    capability_state        TEXT NOT NULL,
    title                   TEXT NOT NULL DEFAULT '',
    author                  TEXT NOT NULL DEFAULT 'unknown',
    page_count              INTEGER NOT NULL DEFAULT 0,
    section_count           INTEGER NOT NULL DEFAULT 0,
    paragraph_count         INTEGER NOT NULL DEFAULT 0,
    table_count             INTEGER NOT NULL DEFAULT 0,
    link_count              INTEGER NOT NULL DEFAULT 0,
    extraction_confidence   TEXT NOT NULL DEFAULT 'unknown',
    content_digest          TEXT NOT NULL,
    warnings_json           TEXT NOT NULL DEFAULT '[]',
    preview_json            TEXT NOT NULL DEFAULT '{}',
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_spreadsheet_records (
    workbook_id             TEXT PRIMARY KEY,
    workspace_root_id       TEXT NOT NULL,
    safe_filename           TEXT NOT NULL,
    format                  TEXT NOT NULL,
    worksheet_count         INTEGER NOT NULL DEFAULT 0,
    formula_count           INTEGER NOT NULL DEFAULT 0,
    external_link_count     INTEGER NOT NULL DEFAULT 0,
    macro_state             TEXT NOT NULL DEFAULT 'none',
    calculation_state       TEXT NOT NULL DEFAULT 'never-evaluated',
    content_digest          TEXT NOT NULL,
    warnings_json           TEXT NOT NULL DEFAULT '[]',
    preview_json            TEXT NOT NULL DEFAULT '{}',
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_email_message_records (
    email_message_id        TEXT PRIMARY KEY,
    workspace_root_id       TEXT,
    safe_filename           TEXT NOT NULL,
    message_id_header       TEXT NOT NULL DEFAULT '',
    from_addr               TEXT NOT NULL DEFAULT '',
    to_json                 TEXT NOT NULL DEFAULT '[]',
    cc_json                 TEXT NOT NULL DEFAULT '[]',
    subject                 TEXT NOT NULL DEFAULT '',
    sent_at                 TEXT,
    html_body_state         TEXT NOT NULL DEFAULT 'absent',
    attachment_count        INTEGER NOT NULL DEFAULT 0,
    attachments_json        TEXT NOT NULL DEFAULT '[]',
    security_warnings_json  TEXT NOT NULL DEFAULT '[]',
    sanitized_preview_text  TEXT NOT NULL DEFAULT '',
    content_digest          TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_email_drafts (
    draft_id                TEXT PRIMARY KEY,
    in_reply_to             TEXT,
    references_json         TEXT NOT NULL DEFAULT '[]',
    to_json                 TEXT NOT NULL DEFAULT '[]',
    cc_json                 TEXT NOT NULL DEFAULT '[]',
    bcc_json                TEXT NOT NULL DEFAULT '[]',
    subject                 TEXT NOT NULL,
    plain_text_body         TEXT NOT NULL,
    html_body               TEXT,
    attachment_refs_json    TEXT NOT NULL DEFAULT '[]',
    security_warnings_json  TEXT NOT NULL DEFAULT '[]',
    status                  TEXT NOT NULL DEFAULT 'draft',
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_data_profiles (
    profile_id              TEXT PRIMARY KEY,
    workspace_root_id       TEXT NOT NULL,
    safe_filename           TEXT NOT NULL,
    format                  TEXT NOT NULL,
    record_count            INTEGER NOT NULL DEFAULT 0,
    field_count             INTEGER NOT NULL DEFAULT 0,
    schema_json             TEXT NOT NULL DEFAULT '[]',
    null_counts_json        TEXT NOT NULL DEFAULT '{}',
    duplicate_count         INTEGER NOT NULL DEFAULT 0,
    validation_warnings_json TEXT NOT NULL DEFAULT '[]',
    content_digest          TEXT NOT NULL,
    profile_revision        INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_data_validation_runs (
    validation_run_id       TEXT PRIMARY KEY,
    profile_id              TEXT NOT NULL REFERENCES sovereign_data_profiles(profile_id),
    rules_json              TEXT NOT NULL DEFAULT '[]',
    results_json            TEXT NOT NULL DEFAULT '[]',
    passed                  INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_productivity_transformations (
    transformation_id       TEXT PRIMARY KEY,
    workspace_root_id       TEXT NOT NULL,
    target_relative_path    TEXT NOT NULL,
    category                TEXT NOT NULL,
    target_format           TEXT NOT NULL,
    operations_json         TEXT NOT NULL DEFAULT '[]',
    safe_preview_json       TEXT NOT NULL DEFAULT '{}',
    content_digest          TEXT NOT NULL,
    estimated_output_size   INTEGER NOT NULL DEFAULT 0,
    warnings_json           TEXT NOT NULL DEFAULT '[]',
    state                   TEXT NOT NULL DEFAULT 'awaiting-approval',
    workspace_proposal_id   TEXT,
    expires_at              TEXT NOT NULL,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_productivity_export_proposals (
    export_proposal_id      TEXT PRIMARY KEY,
    workspace_root_id       TEXT NOT NULL,
    target_relative_path    TEXT NOT NULL,
    target_format           TEXT NOT NULL,
    source_references_json  TEXT NOT NULL DEFAULT '[]',
    safe_preview            TEXT NOT NULL DEFAULT '',
    content_digest          TEXT NOT NULL,
    state                   TEXT NOT NULL DEFAULT 'awaiting-approval',
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_productivity_tool_policy_versions (
    policy_version_id       TEXT PRIMARY KEY,
    version                 TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_prod_docs_ws ON sovereign_document_records(workspace_root_id, created_at);
CREATE INDEX IF NOT EXISTS idx_prod_sheets_ws ON sovereign_spreadsheet_records(workspace_root_id, created_at);
CREATE INDEX IF NOT EXISTS idx_prod_profiles_ws ON sovereign_data_profiles(workspace_root_id, created_at);
CREATE INDEX IF NOT EXISTS idx_prod_transforms_state ON sovereign_productivity_transformations(state, created_at);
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


MIGRATION_V0028 = _MigrationDefinition()
