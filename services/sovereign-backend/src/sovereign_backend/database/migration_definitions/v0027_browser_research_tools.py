"""
Migration v0027: browser-research-tools — Step 55.
Additive. Creates normalized tables for ephemeral browser sessions, request/redirect logs,
research source sets, sources, bounded evidence excerpts, citations, notes, comparisons,
policy versions, and origin rate-limit state.
Never stores cookies, credentials, or complete webpage bodies by default.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0027"]

VERSION = 27
NAME = "browser-research-tools"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds secure browser session, source, evidence, citation, comparison, and rate-limit tables for Step 55."
AFFECTED_COMPONENTS = ["database", "browser_tools", "research_tools"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_browser_sessions (
    browser_session_id      TEXT PRIMARY KEY,
    mode                    TEXT NOT NULL,
    trace_id                TEXT,
    execution_run_id        TEXT,
    authorization_grant_id  TEXT NOT NULL,
    state                   TEXT NOT NULL,
    request_count           INTEGER NOT NULL DEFAULT 0,
    origin_count            INTEGER NOT NULL DEFAULT 0,
    max_pages               INTEGER NOT NULL DEFAULT 20,
    max_origins             INTEGER NOT NULL DEFAULT 10,
    started_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL,
    completed_at            TEXT,
    revision                INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS sovereign_browser_requests (
    request_id              TEXT PRIMARY KEY,
    browser_session_id      TEXT NOT NULL REFERENCES sovereign_browser_sessions(browser_session_id),
    normalized_url          TEXT NOT NULL,
    hostname                TEXT NOT NULL,
    scheme                  TEXT NOT NULL,
    port                    INTEGER NOT NULL,
    method                  TEXT NOT NULL,
    status_code             INTEGER,
    content_type            TEXT,
    content_length          INTEGER,
    content_digest          TEXT,
    robots_state            TEXT NOT NULL DEFAULT 'unknown',
    outcome                 TEXT NOT NULL,
    failure_code            TEXT,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_browser_redirects (
    redirect_id             TEXT PRIMARY KEY,
    request_id              TEXT NOT NULL REFERENCES sovereign_browser_requests(request_id),
    hop_index               INTEGER NOT NULL,
    from_url                TEXT NOT NULL,
    to_url                  TEXT NOT NULL,
    status_code             INTEGER NOT NULL,
    allowed                 INTEGER NOT NULL,
    reason                  TEXT,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_source_sets (
    source_set_id           TEXT PRIMARY KEY,
    project_id              TEXT NOT NULL,
    workspace_id            TEXT,
    task_request_id         TEXT,
    plan_id                 TEXT,
    title                   TEXT NOT NULL,
    description             TEXT NOT NULL DEFAULT '',
    status                  TEXT NOT NULL DEFAULT 'active',
    source_count            INTEGER NOT NULL DEFAULT 0,
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_sources (
    source_id               TEXT PRIMARY KEY,
    source_set_id           TEXT NOT NULL REFERENCES sovereign_research_source_sets(source_set_id),
    normalized_url          TEXT NOT NULL,
    display_url             TEXT NOT NULL,
    hostname                TEXT NOT NULL,
    title                   TEXT NOT NULL DEFAULT '',
    description             TEXT NOT NULL DEFAULT '',
    author                  TEXT NOT NULL DEFAULT 'unknown',
    published_at            TEXT,
    modified_at             TEXT,
    retrieved_at            TEXT NOT NULL,
    content_type            TEXT NOT NULL,
    content_digest          TEXT NOT NULL,
    extraction_confidence   TEXT NOT NULL DEFAULT 'unknown',
    freshness_state         TEXT NOT NULL DEFAULT 'unknown',
    robots_state            TEXT NOT NULL DEFAULT 'unknown',
    citation_state          TEXT NOT NULL DEFAULT 'pending',
    revision                INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS sovereign_research_evidence (
    evidence_id             TEXT PRIMARY KEY,
    source_id               TEXT NOT NULL REFERENCES sovereign_research_sources(source_id),
    claim_id                TEXT NOT NULL,
    excerpt                 TEXT NOT NULL,
    excerpt_start_hint      TEXT,
    safe_summary            TEXT NOT NULL DEFAULT '',
    relevance               TEXT NOT NULL DEFAULT 'medium',
    support_type            TEXT NOT NULL DEFAULT 'context',
    confidence              TEXT NOT NULL DEFAULT 'medium',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_citations (
    citation_id             TEXT PRIMARY KEY,
    source_id               TEXT NOT NULL REFERENCES sovereign_research_sources(source_id),
    citation_style          TEXT NOT NULL,
    author_display          TEXT NOT NULL DEFAULT 'unknown',
    title                   TEXT NOT NULL,
    publisher               TEXT NOT NULL DEFAULT 'unknown',
    published_at            TEXT,
    retrieved_at            TEXT NOT NULL,
    display_url             TEXT NOT NULL,
    locator                 TEXT NOT NULL DEFAULT '',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_notes (
    note_id                 TEXT PRIMARY KEY,
    source_set_id           TEXT NOT NULL REFERENCES sovereign_research_source_sets(source_set_id),
    source_ids_json         TEXT NOT NULL DEFAULT '[]',
    title                   TEXT NOT NULL,
    body_markdown           TEXT NOT NULL,
    contains_analysis       INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_comparisons (
    comparison_id           TEXT PRIMARY KEY,
    source_set_id           TEXT NOT NULL REFERENCES sovereign_research_source_sets(source_set_id),
    topic                   TEXT NOT NULL,
    source_ids_json         TEXT NOT NULL DEFAULT '[]',
    agreements_json         TEXT NOT NULL DEFAULT '[]',
    disagreements_json      TEXT NOT NULL DEFAULT '[]',
    date_differences_json   TEXT NOT NULL DEFAULT '[]',
    scope_differences_json  TEXT NOT NULL DEFAULT '[]',
    evidence_gaps_json      TEXT NOT NULL DEFAULT '[]',
    confidence              TEXT NOT NULL DEFAULT 'medium',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_browser_policy_versions (
    policy_version_id       TEXT PRIMARY KEY,
    version                 TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_origin_rate_limits (
    origin                  TEXT PRIMARY KEY,
    last_request_at         TEXT NOT NULL,
    daily_count             INTEGER NOT NULL DEFAULT 0,
    daily_window_date       TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_browser_sessions_state ON sovereign_browser_sessions(state, started_at);
CREATE INDEX IF NOT EXISTS idx_browser_requests_sess ON sovereign_browser_requests(browser_session_id, created_at);
CREATE INDEX IF NOT EXISTS idx_research_sources_set ON sovereign_research_sources(source_set_id, retrieved_at);
CREATE INDEX IF NOT EXISTS idx_research_evidence_src ON sovereign_research_evidence(source_id, claim_id);
CREATE INDEX IF NOT EXISTS idx_research_citations_src ON sovereign_research_citations(source_id, citation_style);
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


MIGRATION_V0027 = _MigrationDefinition()
