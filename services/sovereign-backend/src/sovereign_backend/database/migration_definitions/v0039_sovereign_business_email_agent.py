"""
Migration v0039: sovereign-business-email-agent — Step 67.
Additive. Creates Sovereign Business and Email Agent settings, workspaces,
stakeholder profiles, recipient records, email drafts, email draft revisions,
email reviews, meeting agendas, meeting notes, action items, documents,
document revisions, risk reviews, exports, evaluations, and policy versions.
Never duplicates Step 56 email-message records.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0039"]

VERSION = 39
NAME = "sovereign-business-email-agent"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = (
    "Adds Sovereign Business and Email Agent settings, workspaces, stakeholders, "
    "recipients, local email drafts/reviews, meetings, action items, business documents, "
    "risk reviews, exports, and evaluations for Step 67."
)
AFFECTED_COMPONENTS = ["database", "agents", "business_agent"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_business_agent_settings (
    settings_id                     TEXT PRIMARY KEY,
    enabled                         INTEGER NOT NULL DEFAULT 0,
    prefer_local_models             INTEGER NOT NULL DEFAULT 1,
    allow_external_with_approval    INTEGER NOT NULL DEFAULT 0,
    require_recipient_review        INTEGER NOT NULL DEFAULT 1,
    block_restricted_external       INTEGER NOT NULL DEFAULT 1,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_workspaces (
    business_workspace_id           TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    workspace_id                    TEXT NOT NULL,
    name                            TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_stakeholder_profiles (
    stakeholder_profile_id          TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    name                            TEXT NOT NULL,
    role                            TEXT NOT NULL DEFAULT '',
    organization                    TEXT NOT NULL DEFAULT '',
    communication_style             TEXT NOT NULL DEFAULT 'professional',
    confidentiality                 TEXT NOT NULL DEFAULT 'internal',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_recipient_records (
    recipient_id                    TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    display_name                    TEXT NOT NULL,
    email_address                   TEXT NOT NULL,
    organization                    TEXT NOT NULL DEFAULT '',
    role                            TEXT NOT NULL DEFAULT '',
    relationship                    TEXT NOT NULL DEFAULT '',
    internal_or_external            TEXT NOT NULL DEFAULT 'external',
    confidentiality_clearance       TEXT NOT NULL DEFAULT 'internal',
    source                          TEXT NOT NULL DEFAULT 'user_supplied',
    verification_state              TEXT NOT NULL DEFAULT 'unconfirmed',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_email_drafts (
    business_email_draft_id         TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    source_message_id               TEXT,
    thread_references_json          TEXT NOT NULL DEFAULT '[]',
    draft_type                      TEXT NOT NULL,
    to_json                         TEXT NOT NULL DEFAULT '[]',
    cc_json                         TEXT NOT NULL DEFAULT '[]',
    bcc_json                        TEXT NOT NULL DEFAULT '[]',
    subject                         TEXT NOT NULL,
    plain_text_body                 TEXT NOT NULL,
    safe_html_body                  TEXT NOT NULL DEFAULT '',
    attachment_references_json      TEXT NOT NULL DEFAULT '[]',
    confidentiality                 TEXT NOT NULL DEFAULT 'internal',
    risk_level                      TEXT NOT NULL DEFAULT 'moderate',
    recipient_review_state          TEXT NOT NULL DEFAULT 'pending',
    content_review_state            TEXT NOT NULL DEFAULT 'pending',
    status                          TEXT NOT NULL DEFAULT 'draft',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_email_draft_revisions (
    revision_id                     TEXT PRIMARY KEY,
    business_email_draft_id         TEXT NOT NULL,
    revision_number                 INTEGER NOT NULL,
    subject                         TEXT NOT NULL,
    plain_text_body                 TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_email_reviews (
    review_id                       TEXT PRIMARY KEY,
    business_email_draft_id         TEXT NOT NULL,
    recipient_warnings_json         TEXT NOT NULL DEFAULT '[]',
    subject_warnings_json           TEXT NOT NULL DEFAULT '[]',
    body_warnings_json              TEXT NOT NULL DEFAULT '[]',
    attachment_warnings_json        TEXT NOT NULL DEFAULT '[]',
    bcc_visible                     INTEGER NOT NULL DEFAULT 1,
    confirmed_by_user               INTEGER NOT NULL DEFAULT 0,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_meeting_agendas (
    meeting_agenda_id               TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    title                           TEXT NOT NULL,
    objective                       TEXT NOT NULL,
    participants_json               TEXT NOT NULL DEFAULT '[]',
    date_reference                  TEXT,
    duration                        TEXT,
    topics_json                     TEXT NOT NULL DEFAULT '[]',
    preparation_json                TEXT NOT NULL DEFAULT '[]',
    decisions_needed_json           TEXT NOT NULL DEFAULT '[]',
    materials_json                  TEXT NOT NULL DEFAULT '[]',
    owner                           TEXT,
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_meeting_notes (
    meeting_notes_id                TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    title                           TEXT NOT NULL,
    participants_json               TEXT NOT NULL DEFAULT '[]',
    date_reference                  TEXT,
    summary                         TEXT NOT NULL,
    discussion_points_json          TEXT NOT NULL DEFAULT '[]',
    decisions_json                  TEXT NOT NULL DEFAULT '[]',
    action_items_json               TEXT NOT NULL DEFAULT '[]',
    risks_json                      TEXT NOT NULL DEFAULT '[]',
    open_questions_json             TEXT NOT NULL DEFAULT '[]',
    source_references_json          TEXT NOT NULL DEFAULT '[]',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_action_items (
    action_item_id                  TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    source_type                     TEXT NOT NULL,
    source_id                       TEXT NOT NULL,
    title                           TEXT NOT NULL,
    description                     TEXT NOT NULL DEFAULT '',
    owner                           TEXT,
    due_date                        TEXT,
    priority                        TEXT NOT NULL DEFAULT 'medium',
    status                          TEXT NOT NULL DEFAULT 'proposed',
    confidence                      REAL NOT NULL DEFAULT 0.8,
    verification_state              TEXT NOT NULL DEFAULT 'unverified',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_documents (
    document_id                     TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    document_type                   TEXT NOT NULL,
    title                           TEXT NOT NULL,
    confidentiality                 TEXT NOT NULL DEFAULT 'internal',
    risk_level                      TEXT NOT NULL DEFAULT 'moderate',
    content                         TEXT NOT NULL,
    review_warning                  TEXT,
    status                          TEXT NOT NULL DEFAULT 'draft',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_document_revisions (
    revision_id                     TEXT PRIMARY KEY,
    document_id                     TEXT NOT NULL,
    revision_number                 INTEGER NOT NULL,
    content                         TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_risk_reviews (
    risk_review_id                  TEXT PRIMARY KEY,
    target_type                     TEXT NOT NULL,
    target_id                       TEXT NOT NULL,
    risk_level                      TEXT NOT NULL,
    high_risk_domain                TEXT,
    warnings_json                   TEXT NOT NULL DEFAULT '[]',
    requires_human_review           INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_exports (
    export_id                       TEXT PRIMARY KEY,
    target_type                     TEXT NOT NULL,
    target_id                       TEXT NOT NULL,
    export_format                   TEXT NOT NULL,
    filename                        TEXT NOT NULL,
    package_json                    TEXT NOT NULL DEFAULT '{}',
    status                          TEXT NOT NULL DEFAULT 'proposed',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_business_evaluations (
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

CREATE TABLE IF NOT EXISTS sovereign_business_policy_versions (
    policy_version_id               TEXT PRIMARY KEY,
    version_tag                     TEXT NOT NULL,
    excluded_capabilities_json      TEXT NOT NULL,
    risk_rules_json                 TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_biz_drafts_project
    ON sovereign_business_email_drafts(project_id, status);
CREATE INDEX IF NOT EXISTS idx_biz_actions_project
    ON sovereign_business_action_items(project_id, status);
CREATE INDEX IF NOT EXISTS idx_biz_docs_project
    ON sovereign_business_documents(project_id, document_type);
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


MIGRATION_V0039 = _MigrationDefinition()
