"""
Migration v0038: sovereign-writing-publishing-agent — Step 66.
Additive. Creates Sovereign Writing and Publishing Agent settings, projects,
audience profiles, style guides, terminology, outlines, outline revisions,
drafts, draft revisions, source bindings, claims, citations, editorial reviews,
review issues, exports, evaluations, and policy versions.
Never duplicates Step 63 citation records where references are sufficient.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0038"]

VERSION = 38
NAME = "sovereign-writing-publishing-agent"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = (
    "Adds Sovereign Writing and Publishing Agent settings, writing projects, "
    "audience profiles, style guides, terminology, outlines, drafts, revisions, "
    "source bindings, claims, citations, editorial reviews, exports, and evaluations for Step 66."
)
AFFECTED_COMPONENTS = ["database", "agents", "writing_agent"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_writing_agent_settings (
    settings_id                     TEXT PRIMARY KEY,
    enabled                         INTEGER NOT NULL DEFAULT 0,
    prefer_local_models             INTEGER NOT NULL DEFAULT 1,
    allow_external_with_approval    INTEGER NOT NULL DEFAULT 0,
    require_outline_for_long_form   INTEGER NOT NULL DEFAULT 1,
    max_quote_words                 INTEGER NOT NULL DEFAULT 60,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_projects (
    writing_project_id              TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    workspace_id                    TEXT NOT NULL,
    title                           TEXT NOT NULL,
    content_type                    TEXT NOT NULL,
    purpose                         TEXT NOT NULL,
    audience_profile_id             TEXT,
    style_guide_id                  TEXT,
    language                        TEXT NOT NULL DEFAULT 'en',
    status                          TEXT NOT NULL DEFAULT 'idea',
    target_length                   INTEGER NOT NULL DEFAULT 1000,
    source_policy                   TEXT NOT NULL DEFAULT 'explicit_only',
    citation_policy                 TEXT NOT NULL DEFAULT 'inline-source-labels',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_audience_profiles (
    audience_profile_id             TEXT PRIMARY KEY,
    name                            TEXT NOT NULL,
    expertise_level                 TEXT NOT NULL DEFAULT 'general',
    industry                        TEXT,
    role                            TEXT,
    reading_level                   TEXT NOT NULL DEFAULT 'accessible',
    language                        TEXT NOT NULL DEFAULT 'en',
    region                          TEXT,
    accessibility_notes             TEXT,
    preferred_examples_json         TEXT NOT NULL DEFAULT '[]',
    avoided_assumptions_json        TEXT NOT NULL DEFAULT '[]',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_style_guides (
    style_guide_id                  TEXT PRIMARY KEY,
    name                            TEXT NOT NULL,
    scope                           TEXT NOT NULL DEFAULT 'writing-project',
    language                        TEXT NOT NULL DEFAULT 'en',
    tone                            TEXT NOT NULL DEFAULT 'professional',
    rules_json                      TEXT NOT NULL DEFAULT '{}',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_terminology (
    term_id                         TEXT PRIMARY KEY,
    writing_project_id              TEXT NOT NULL,
    term                            TEXT NOT NULL,
    preferred_form                  TEXT NOT NULL,
    prohibited_forms_json           TEXT NOT NULL DEFAULT '[]',
    definition                      TEXT NOT NULL DEFAULT '',
    scope                           TEXT NOT NULL DEFAULT 'writing-project',
    case_sensitive                  INTEGER NOT NULL DEFAULT 0,
    source                          TEXT,
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_outlines (
    outline_id                      TEXT PRIMARY KEY,
    writing_project_id              TEXT NOT NULL,
    current_revision                INTEGER NOT NULL DEFAULT 1,
    status                          TEXT NOT NULL DEFAULT 'draft',
    approved_at                     TEXT,
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_outline_revisions (
    outline_revision_id             TEXT PRIMARY KEY,
    outline_id                      TEXT NOT NULL,
    writing_project_id              TEXT NOT NULL,
    revision_number                 INTEGER NOT NULL,
    title                           TEXT NOT NULL,
    thesis_or_objective             TEXT NOT NULL,
    sections_json                   TEXT NOT NULL DEFAULT '[]',
    source_needs_json               TEXT NOT NULL DEFAULT '[]',
    word_budget                     INTEGER NOT NULL DEFAULT 1000,
    citation_needs_json             TEXT NOT NULL DEFAULT '[]',
    open_questions_json             TEXT NOT NULL DEFAULT '[]',
    risks_json                      TEXT NOT NULL DEFAULT '[]',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_drafts (
    draft_id                        TEXT PRIMARY KEY,
    writing_project_id              TEXT NOT NULL,
    outline_id                      TEXT,
    current_revision                INTEGER NOT NULL DEFAULT 1,
    status                          TEXT NOT NULL DEFAULT 'drafting',
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_draft_revisions (
    draft_revision_id               TEXT PRIMARY KEY,
    draft_id                        TEXT NOT NULL,
    writing_project_id              TEXT NOT NULL,
    parent_revision_id              TEXT,
    revision_number                 INTEGER NOT NULL,
    content                         TEXT NOT NULL,
    content_digest                  TEXT NOT NULL,
    change_summary                  TEXT NOT NULL DEFAULT '',
    editorial_state                 TEXT NOT NULL DEFAULT 'pending',
    citation_state                  TEXT NOT NULL DEFAULT 'pending',
    originality_state               TEXT NOT NULL DEFAULT 'unknown',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_source_bindings (
    source_binding_id               TEXT PRIMARY KEY,
    writing_project_id              TEXT NOT NULL,
    source_id                       TEXT NOT NULL,
    source_revision                 TEXT NOT NULL,
    source_type                     TEXT NOT NULL,
    active                          INTEGER NOT NULL DEFAULT 1,
    confidential                    INTEGER NOT NULL DEFAULT 0,
    excerpt_text                    TEXT,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_claims (
    claim_id                        TEXT PRIMARY KEY,
    draft_id                        TEXT NOT NULL,
    draft_revision_id               TEXT NOT NULL,
    claim_text                      TEXT NOT NULL,
    support_status                  TEXT NOT NULL DEFAULT 'unsupported',
    citation_id                     TEXT,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_citations (
    citation_id                     TEXT PRIMARY KEY,
    draft_id                        TEXT NOT NULL,
    source_id                       TEXT NOT NULL,
    source_revision                 TEXT NOT NULL,
    citation_label                  TEXT NOT NULL,
    locator                         TEXT,
    citation_style                  TEXT NOT NULL DEFAULT 'inline-source-labels',
    valid                           INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_editorial_reviews (
    review_id                       TEXT PRIMARY KEY,
    draft_id                        TEXT NOT NULL,
    draft_revision_id               TEXT NOT NULL,
    readability_json                TEXT NOT NULL DEFAULT '{}',
    originality_state               TEXT NOT NULL DEFAULT 'low-overlap',
    readiness_status                TEXT NOT NULL DEFAULT 'not-ready',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_review_issues (
    issue_id                        TEXT PRIMARY KEY,
    review_id                       TEXT NOT NULL,
    draft_id                        TEXT NOT NULL,
    category                        TEXT NOT NULL,
    severity                        TEXT NOT NULL,
    location                        TEXT NOT NULL,
    description                     TEXT NOT NULL,
    suggested_change                TEXT NOT NULL,
    requires_source                 INTEGER NOT NULL DEFAULT 0,
    status                          TEXT NOT NULL DEFAULT 'open',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_exports (
    export_id                       TEXT PRIMARY KEY,
    draft_id                        TEXT NOT NULL,
    writing_project_id              TEXT NOT NULL,
    export_format                   TEXT NOT NULL,
    filename                        TEXT NOT NULL,
    active_content_removed          INTEGER NOT NULL DEFAULT 1,
    citations_preserved             INTEGER NOT NULL DEFAULT 1,
    package_json                    TEXT NOT NULL DEFAULT '{}',
    status                          TEXT NOT NULL DEFAULT 'proposed',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_evaluations (
    evaluation_id                   TEXT PRIMARY KEY,
    suite_name                      TEXT NOT NULL,
    agent_version                   TEXT NOT NULL,
    total_cases                     INTEGER NOT NULL DEFAULT 0,
    passed_cases                    INTEGER NOT NULL DEFAULT 0,
    failed_cases                    INTEGER NOT NULL DEFAULT 0,
    categories_json                 TEXT NOT NULL DEFAULT '{}',
    status                          TEXT NOT NULL DEFAULT 'completed',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_writing_policy_versions (
    policy_version_id               TEXT PRIMARY KEY,
    version_tag                     TEXT NOT NULL,
    excluded_actions_json           TEXT NOT NULL,
    copyright_limits_json           TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_writing_projects_scope
    ON sovereign_writing_projects(project_id, workspace_id, status);
CREATE INDEX IF NOT EXISTS idx_writing_drafts_project
    ON sovereign_writing_drafts(writing_project_id, status);
CREATE INDEX IF NOT EXISTS idx_writing_claims_draft
    ON sovereign_writing_claims(draft_id, support_status);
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


MIGRATION_V0038 = _MigrationDefinition()
