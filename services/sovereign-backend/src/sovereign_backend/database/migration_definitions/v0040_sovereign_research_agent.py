"""
Migration v0040: sovereign-research-agent — Step 68.
Additive. Creates Sovereign Research Agent settings, projects, questions,
scopes, plans, query plans, sources, source reviews, evidence, claims,
claim-evidence links, contradictions, gaps, comparisons, timelines,
reports, report revisions, exports, evaluations, and policy versions.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0040"]

VERSION = 40
NAME = "sovereign-research-agent"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = (
    "Adds Sovereign Research Agent settings, projects, questions, scopes, plans, "
    "query plans, sources, source reviews, evidence, claims, contradictions, gaps, "
    "comparisons, timelines, reports, exports, and evaluations for Step 68."
)
AFFECTED_COMPONENTS = ["database", "agents", "research_agent"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_research_agent_settings (
    settings_id                     TEXT PRIMARY KEY,
    enabled                         INTEGER NOT NULL DEFAULT 0,
    allow_browser_research          INTEGER NOT NULL DEFAULT 0,
    prefer_local_models             INTEGER NOT NULL DEFAULT 1,
    allow_external_with_approval    INTEGER NOT NULL DEFAULT 0,
    max_sources                     INTEGER NOT NULL DEFAULT 50,
    max_pages_per_domain            INTEGER NOT NULL DEFAULT 10,
    max_public_domains              INTEGER NOT NULL DEFAULT 20,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_projects (
    research_project_id             TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    workspace_id                    TEXT NOT NULL,
    title                           TEXT NOT NULL,
    description                     TEXT NOT NULL DEFAULT '',
    research_type                   TEXT NOT NULL,
    risk_level                      TEXT NOT NULL DEFAULT 'low',
    status                          TEXT NOT NULL DEFAULT 'draft',
    research_question_id            TEXT,
    source_strategy_id              TEXT,
    citation_style                  TEXT NOT NULL DEFAULT 'inline-source-labels',
    target_output                   TEXT NOT NULL DEFAULT 'report',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_questions (
    research_question_id            TEXT PRIMARY KEY,
    research_project_id             TEXT NOT NULL,
    question                        TEXT NOT NULL,
    question_type                   TEXT NOT NULL DEFAULT 'general',
    scope_summary                   TEXT NOT NULL DEFAULT '',
    jurisdiction                    TEXT,
    time_range                      TEXT,
    freshness_requirement           TEXT NOT NULL DEFAULT 'stable',
    target_audience                 TEXT,
    required_depth                  TEXT NOT NULL DEFAULT 'standard',
    known_assumptions_json          TEXT NOT NULL DEFAULT '[]',
    excluded_topics_json            TEXT NOT NULL DEFAULT '[]',
    source_constraints_json         TEXT NOT NULL DEFAULT '[]',
    status                          TEXT NOT NULL DEFAULT 'draft',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_scopes (
    scope_id                        TEXT PRIMARY KEY,
    research_project_id             TEXT NOT NULL,
    topics_json                     TEXT NOT NULL DEFAULT '[]',
    excluded_topics_json            TEXT NOT NULL DEFAULT '[]',
    language                        TEXT NOT NULL DEFAULT 'en',
    maximum_sources                 INTEGER NOT NULL DEFAULT 50,
    maximum_pages_per_domain        INTEGER NOT NULL DEFAULT 10,
    maximum_retrieval_minutes       INTEGER NOT NULL DEFAULT 20,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_plans (
    plan_id                         TEXT PRIMARY KEY,
    research_project_id             TEXT NOT NULL,
    local_first                     INTEGER NOT NULL DEFAULT 1,
    steps_json                      TEXT NOT NULL DEFAULT '[]',
    status                          TEXT NOT NULL DEFAULT 'awaiting-plan-approval',
    approved_at                     TEXT,
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_query_plans (
    query_plan_id                   TEXT PRIMARY KEY,
    research_project_id             TEXT NOT NULL,
    query                           TEXT NOT NULL,
    purpose                         TEXT NOT NULL,
    source_category_target          TEXT NOT NULL DEFAULT 'official-primary',
    domain_allowlist_json           TEXT NOT NULL DEFAULT '[]',
    domain_blocklist_json           TEXT NOT NULL DEFAULT '[]',
    maximum_results                 INTEGER NOT NULL DEFAULT 10,
    status                          TEXT NOT NULL DEFAULT 'pending',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_agent_sources (
    research_source_id              TEXT PRIMARY KEY,
    research_project_id             TEXT NOT NULL,
    source_type                     TEXT NOT NULL,
    source_category                 TEXT NOT NULL,
    title                           TEXT NOT NULL,
    publisher                       TEXT NOT NULL DEFAULT '',
    authors_json                    TEXT NOT NULL DEFAULT '[]',
    publication_date                TEXT,
    retrieved_at                    TEXT,
    safe_url_display                TEXT,
    source_revision                 TEXT NOT NULL DEFAULT 'rev-1',
    language                        TEXT NOT NULL DEFAULT 'en',
    jurisdiction                    TEXT,
    quality_dimensions_json         TEXT NOT NULL DEFAULT '{}',
    freshness_state                 TEXT NOT NULL DEFAULT 'stable',
    access_state                    TEXT NOT NULL DEFAULT 'available',
    content_digest                  TEXT NOT NULL DEFAULT '',
    status                          TEXT NOT NULL DEFAULT 'discovered',
    warnings_json                   TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS sovereign_research_source_reviews (
    source_review_id                TEXT PRIMARY KEY,
    research_source_id              TEXT NOT NULL,
    research_project_id             TEXT NOT NULL,
    decision                        TEXT NOT NULL,
    reason                          TEXT,
    quality_dimensions_json         TEXT NOT NULL DEFAULT '{}',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_agent_evidence (
    research_evidence_id            TEXT PRIMARY KEY,
    research_project_id             TEXT NOT NULL,
    research_source_id              TEXT NOT NULL,
    source_revision                 TEXT NOT NULL,
    source_locator                  TEXT NOT NULL,
    evidence_type                   TEXT NOT NULL,
    evidence_text                   TEXT NOT NULL,
    content_digest                  TEXT NOT NULL,
    claim_relevance                 TEXT NOT NULL DEFAULT 'direct',
    strength                        TEXT NOT NULL DEFAULT 'acceptable',
    limitations                     TEXT NOT NULL DEFAULT '',
    freshness_state                 TEXT NOT NULL DEFAULT 'stable',
    injection_state                 TEXT NOT NULL DEFAULT 'none',
    accepted                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_claims (
    research_claim_id               TEXT PRIMARY KEY,
    research_project_id             TEXT NOT NULL,
    claim_text                      TEXT NOT NULL,
    claim_type                      TEXT NOT NULL DEFAULT 'factual',
    importance                      TEXT NOT NULL DEFAULT 'medium',
    support_state                   TEXT NOT NULL DEFAULT 'unsupported',
    confidence                      REAL NOT NULL DEFAULT 0.5,
    freshness_state                 TEXT NOT NULL DEFAULT 'stable',
    status                          TEXT NOT NULL DEFAULT 'open',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_claim_evidence (
    link_id                         TEXT PRIMARY KEY,
    research_claim_id               TEXT NOT NULL,
    research_evidence_id            TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_contradictions (
    research_contradiction_id       TEXT PRIMARY KEY,
    research_project_id             TEXT NOT NULL,
    claim_id                        TEXT NOT NULL,
    source_ids_json                 TEXT NOT NULL DEFAULT '[]',
    evidence_ids_json               TEXT NOT NULL DEFAULT '[]',
    disagreement_type               TEXT NOT NULL DEFAULT 'factual',
    safe_summary                    TEXT NOT NULL,
    possible_causes_json            TEXT NOT NULL DEFAULT '[]',
    resolution_state                TEXT NOT NULL DEFAULT 'unresolved',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_gaps (
    research_gap_id                 TEXT PRIMARY KEY,
    research_project_id             TEXT NOT NULL,
    question                        TEXT NOT NULL,
    required_evidence               TEXT NOT NULL,
    reason                          TEXT NOT NULL,
    impact                          TEXT NOT NULL DEFAULT 'moderate',
    recommended_next_step           TEXT NOT NULL DEFAULT '',
    status                          TEXT NOT NULL DEFAULT 'open',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_agent_comparisons (
    comparison_id                   TEXT PRIMARY KEY,
    research_project_id             TEXT NOT NULL,
    entities_json                   TEXT NOT NULL DEFAULT '[]',
    criteria_json                   TEXT NOT NULL DEFAULT '[]',
    rows_json                       TEXT NOT NULL DEFAULT '[]',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_timelines (
    timeline_id                     TEXT PRIMARY KEY,
    research_project_id             TEXT NOT NULL,
    events_json                     TEXT NOT NULL DEFAULT '[]',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_reports (
    research_report_id              TEXT PRIMARY KEY,
    research_project_id             TEXT NOT NULL,
    current_revision                INTEGER NOT NULL DEFAULT 1,
    title                           TEXT NOT NULL,
    created_at                      TEXT NOT NULL,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_report_revisions (
    report_revision_id              TEXT PRIMARY KEY,
    research_report_id              TEXT NOT NULL,
    research_project_id             TEXT NOT NULL,
    revision_number                 INTEGER NOT NULL,
    executive_summary               TEXT NOT NULL,
    method                          TEXT NOT NULL,
    findings_json                   TEXT NOT NULL DEFAULT '[]',
    claims_json                     TEXT NOT NULL DEFAULT '[]',
    contradictions_json             TEXT NOT NULL DEFAULT '[]',
    limitations_json                TEXT NOT NULL DEFAULT '[]',
    gaps_json                       TEXT NOT NULL DEFAULT '[]',
    conclusion                      TEXT NOT NULL,
    citations_json                  TEXT NOT NULL DEFAULT '[]',
    content_digest                  TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_exports (
    export_id                       TEXT PRIMARY KEY,
    research_report_id              TEXT NOT NULL,
    research_project_id             TEXT NOT NULL,
    export_format                   TEXT NOT NULL,
    filename                        TEXT NOT NULL,
    package_json                    TEXT NOT NULL DEFAULT '{}',
    status                          TEXT NOT NULL DEFAULT 'proposed',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_research_evaluations (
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

CREATE TABLE IF NOT EXISTS sovereign_research_policy_versions (
    policy_version_id               TEXT PRIMARY KEY,
    version_tag                     TEXT NOT NULL,
    excluded_capabilities_json      TEXT NOT NULL,
    browser_rules_json              TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_res_proj_scope
    ON sovereign_research_projects(project_id, workspace_id, status);
CREATE INDEX IF NOT EXISTS idx_res_src_proj
    ON sovereign_research_agent_sources(research_project_id, status);
CREATE INDEX IF NOT EXISTS idx_res_ev_proj
    ON sovereign_research_agent_evidence(research_project_id, accepted);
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


MIGRATION_V0040 = _MigrationDefinition()
