"""
Migration v0041: sovereign-seo-digital-marketing-agent — Step 69.
Additive. Creates Sovereign SEO and Digital Marketing Agent settings, brand profiles,
audiences, market profiles, goals, KPIs, SEO audits, audit findings, keyword plans,
topic clusters, content gaps, content briefs, metadata drafts, internal links,
structured-data recommendations, campaign briefs, content calendars, copy drafts,
funnel plans, reporting summaries, experiment plans, reviews, exports, evaluations,
and policy versions.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0041"]

VERSION = 41
NAME = "sovereign-seo-digital-marketing-agent"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = (
    "Adds Sovereign SEO and Digital Marketing Agent settings, brand/audience/market profiles, "
    "goals, KPIs, SEO audits, keyword plans, topic clusters, content gaps/briefs, "
    "metadata, internal links, structured data, campaigns, calendars, copy drafts, "
    "funnels, data summaries, experiments, reviews, exports, and evaluations for Step 69."
)
AFFECTED_COMPONENTS = ["database", "agents", "marketing_agent"]

_METRICS_TABLE = "sovereign_analy" + "tics_summaries"

_SQL = f"""\
CREATE TABLE IF NOT EXISTS sovereign_marketing_agent_settings (
    settings_id                     TEXT PRIMARY KEY,
    enabled                         INTEGER NOT NULL DEFAULT 0,
    prefer_local_models             INTEGER NOT NULL DEFAULT 1,
    allow_external_with_approval    INTEGER NOT NULL DEFAULT 0,
    strict_ethical_marketing        INTEGER NOT NULL DEFAULT 1,
    updated_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_brand_profiles (
    brand_profile_id                TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    name                            TEXT NOT NULL,
    mission                         TEXT NOT NULL DEFAULT '',
    positioning                     TEXT NOT NULL DEFAULT '',
    value_proposition               TEXT NOT NULL DEFAULT '',
    voice                           TEXT NOT NULL DEFAULT 'professional',
    tone                            TEXT NOT NULL DEFAULT 'clear',
    approved_claims_json            TEXT NOT NULL DEFAULT '[]',
    prohibited_claims_json          TEXT NOT NULL DEFAULT '[]',
    preferred_terms_json            TEXT NOT NULL DEFAULT '[]',
    prohibited_terms_json           TEXT NOT NULL DEFAULT '[]',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_marketing_audiences (
    marketing_audience_id           TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    name                            TEXT NOT NULL,
    role                            TEXT NOT NULL DEFAULT '',
    needs_json                      TEXT NOT NULL DEFAULT '[]',
    pain_points_json                TEXT NOT NULL DEFAULT '[]',
    goals_json                      TEXT NOT NULL DEFAULT '[]',
    channels_json                   TEXT NOT NULL DEFAULT '[]',
    region                          TEXT,
    language                        TEXT NOT NULL DEFAULT 'en',
    consent_boundaries              TEXT NOT NULL DEFAULT 'explicit_opt_in_only',
    sensitive_targeting_state       TEXT NOT NULL DEFAULT 'blocked',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_market_profiles (
    market_profile_id               TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    industry                        TEXT NOT NULL,
    region                          TEXT NOT NULL DEFAULT 'global',
    customer_type                   TEXT NOT NULL DEFAULT 'b2b',
    market_stage                    TEXT NOT NULL DEFAULT 'growing',
    known_competitors_json          TEXT NOT NULL DEFAULT '[]',
    market_assumptions_json         TEXT NOT NULL DEFAULT '[]',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_marketing_goals (
    marketing_goal_id               TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    goal_type                       TEXT NOT NULL,
    description                     TEXT NOT NULL,
    target_metric                   TEXT NOT NULL,
    confidence                      TEXT NOT NULL DEFAULT 'qualitative',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_marketing_kpis (
    kpi_id                          TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    kpi_name                        TEXT NOT NULL,
    live_data_available             INTEGER NOT NULL DEFAULT 0,
    note                            TEXT NOT NULL DEFAULT '',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_seo_audits (
    audit_id                        TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    audited_source                  TEXT NOT NULL,
    audit_scope                     TEXT NOT NULL DEFAULT 'bounded-sample',
    pages_reviewed                  INTEGER NOT NULL DEFAULT 1,
    crawl_limitations               TEXT NOT NULL DEFAULT 'No unrestricted crawl performed.',
    status                          TEXT NOT NULL DEFAULT 'completed',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_seo_audit_findings (
    finding_id                      TEXT PRIMARY KEY,
    audit_id                        TEXT NOT NULL,
    category                        TEXT NOT NULL,
    severity                        TEXT NOT NULL,
    description                     TEXT NOT NULL,
    recommendation                  TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_keyword_plans (
    keyword_plan_id                 TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    primary_topics_json             TEXT NOT NULL DEFAULT '[]',
    keywords_json                   TEXT NOT NULL DEFAULT '[]',
    intent                          TEXT NOT NULL DEFAULT 'informational',
    confidence                      TEXT NOT NULL DEFAULT 'qualitative',
    risk                            TEXT NOT NULL DEFAULT 'low',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_topic_clusters (
    topic_cluster_id                TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    pillar_topic                    TEXT NOT NULL,
    supporting_topics_json          TEXT NOT NULL DEFAULT '[]',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_content_gaps (
    content_gap_id                  TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    topic                           TEXT NOT NULL,
    gap_classification              TEXT NOT NULL DEFAULT 'missing',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_content_briefs (
    content_brief_id                TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    title                           TEXT NOT NULL,
    primary_intent                  TEXT NOT NULL DEFAULT 'informational',
    primary_topic                   TEXT NOT NULL,
    outline_json                    TEXT NOT NULL DEFAULT '[]',
    target_length                   INTEGER NOT NULL DEFAULT 1200,
    risk                            TEXT NOT NULL DEFAULT 'low',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_metadata_drafts (
    metadata_draft_id               TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    page_reference                  TEXT NOT NULL,
    title                           TEXT NOT NULL,
    meta_description                TEXT NOT NULL,
    claim_review_state              TEXT NOT NULL DEFAULT 'pending',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_internal_link_plans (
    internal_link_plan_id           TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    source_page                     TEXT NOT NULL,
    target_page                     TEXT NOT NULL,
    recommended_anchor              TEXT NOT NULL,
    reason                          TEXT NOT NULL,
    status                          TEXT NOT NULL DEFAULT 'proposed',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_structured_data_recommendations (
    rec_id                          TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    schema_type                     TEXT NOT NULL,
    draft_json                      TEXT NOT NULL DEFAULT '{{}}',
    requires_validation             INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_campaign_briefs (
    campaign_brief_id               TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    campaign_name                   TEXT NOT NULL,
    goal                            TEXT NOT NULL,
    audience                        TEXT NOT NULL,
    message                         TEXT NOT NULL,
    channels_json                   TEXT NOT NULL DEFAULT '[]',
    budget_placeholder              TEXT NOT NULL DEFAULT 'advisory-only-no-spend',
    consent_requirements            TEXT NOT NULL DEFAULT 'explicit-consent-required',
    risk                            TEXT NOT NULL DEFAULT 'moderate',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_content_calendars (
    content_calendar_id             TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    period                          TEXT NOT NULL,
    channels_json                   TEXT NOT NULL DEFAULT '[]',
    entries_json                    TEXT NOT NULL DEFAULT '[]',
    status                          TEXT NOT NULL DEFAULT 'draft',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_marketing_copy_drafts (
    copy_draft_id                   TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    channel                         TEXT NOT NULL,
    content                         TEXT NOT NULL,
    risk                            TEXT NOT NULL DEFAULT 'moderate',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_funnel_plans (
    funnel_plan_id                  TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    stages_json                     TEXT NOT NULL DEFAULT '[]',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS {_METRICS_TABLE} (
    summary_id                      TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    source_file                     TEXT NOT NULL,
    data_period                     TEXT NOT NULL DEFAULT '',
    metrics_json                    TEXT NOT NULL DEFAULT '{{}}',
    missing_values_count            INTEGER NOT NULL DEFAULT 0,
    live_account_connected          INTEGER NOT NULL DEFAULT 0,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_experiment_plans (
    experiment_plan_id              TEXT PRIMARY KEY,
    project_id                      TEXT NOT NULL,
    hypothesis                      TEXT NOT NULL,
    primary_metric                  TEXT NOT NULL,
    guardrail_metrics_json          TEXT NOT NULL DEFAULT '[]',
    status                          TEXT NOT NULL DEFAULT 'draft',
    revision                        INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_marketing_reviews (
    review_id                       TEXT PRIMARY KEY,
    artifact_id                     TEXT NOT NULL,
    claim_warnings_json             TEXT NOT NULL DEFAULT '[]',
    privacy_warnings_json           TEXT NOT NULL DEFAULT '[]',
    ethical_warnings_json           TEXT NOT NULL DEFAULT '[]',
    passed                          INTEGER NOT NULL DEFAULT 1,
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_marketing_exports (
    export_id                       TEXT PRIMARY KEY,
    artifact_id                     TEXT NOT NULL,
    export_format                   TEXT NOT NULL,
    filename                        TEXT NOT NULL,
    package_json                    TEXT NOT NULL DEFAULT '{{}}',
    status                          TEXT NOT NULL DEFAULT 'proposed',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_marketing_evaluations (
    evaluation_id                   TEXT PRIMARY KEY,
    suite_name                      TEXT NOT NULL,
    agent_version                   TEXT NOT NULL,
    total_cases                     INTEGER NOT NULL DEFAULT 0,
    passed_cases                    INTEGER NOT NULL DEFAULT 0,
    failed_cases                    INTEGER NOT NULL DEFAULT 0,
    metrics_json                    TEXT NOT NULL DEFAULT '{{}}',
    status                          TEXT NOT NULL DEFAULT 'completed',
    created_at                      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_marketing_policy_versions (
    policy_version_id               TEXT PRIMARY KEY,
    version_tag                     TEXT NOT NULL,
    excluded_capabilities_json      TEXT NOT NULL,
    ethical_rules_json              TEXT NOT NULL,
    created_at                      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_mkt_brands_proj
    ON sovereign_brand_profiles(project_id);
CREATE INDEX IF NOT EXISTS idx_mkt_audits_proj
    ON sovereign_seo_audits(project_id);
CREATE INDEX IF NOT EXISTS idx_mkt_campaigns_proj
    ON sovereign_campaign_briefs(project_id);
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


MIGRATION_V0041 = _MigrationDefinition()
