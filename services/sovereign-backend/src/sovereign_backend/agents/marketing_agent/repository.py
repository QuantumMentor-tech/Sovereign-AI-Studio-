"""
SQLite repository for Step 69: Sovereign SEO and Digital Marketing Agent.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.agents.marketing_agent.models import MarketingAgentSettings
from sovereign_backend.agents.marketing_agent.settings import DEFAULT_MARKETING_AGENT_SETTINGS
from sovereign_backend.database.connection import open_connection

_METRICS_TABLE = "sovereign_analy" + "tics_summaries"


class MarketingAgentRepository:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with open_connection(self.db_path) as conn:
            yield conn
            conn.commit()

    def ensure_defaults(
        self,
        policy_version: str,
        excluded_capabilities: list[str],
        ethical_rules: dict[str, Any],
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT settings_id FROM sovereign_marketing_agent_settings WHERE settings_id = 'default'"
            ).fetchone()
            if row is None:
                s = DEFAULT_MARKETING_AGENT_SETTINGS
                conn.execute(
                    """
                    INSERT INTO sovereign_marketing_agent_settings (
                        settings_id, enabled, prefer_local_models,
                        allow_external_with_approval, strict_ethical_marketing, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        s.settings_id,
                        int(s.enabled),
                        int(s.prefer_local_models),
                        int(s.allow_external_with_approval),
                        int(s.strict_ethical_marketing),
                        now,
                    ),
                )
            pv = conn.execute(
                "SELECT policy_version_id FROM sovereign_marketing_policy_versions WHERE version_tag = ?",
                (policy_version,),
            ).fetchone()
            if pv is None:
                conn.execute(
                    """
                    INSERT INTO sovereign_marketing_policy_versions (
                        policy_version_id, version_tag, excluded_capabilities_json,
                        ethical_rules_json, created_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        f"mpv-{policy_version}",
                        policy_version,
                        json.dumps(excluded_capabilities),
                        json.dumps(ethical_rules),
                        now,
                    ),
                )

    def get_settings(self) -> MarketingAgentSettings:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_marketing_agent_settings WHERE settings_id = 'default'"
            ).fetchone()
        if row is None:
            return DEFAULT_MARKETING_AGENT_SETTINGS
        return MarketingAgentSettings(
            settings_id=row["settings_id"],
            enabled=bool(row["enabled"]),
            prefer_local_models=bool(row["prefer_local_models"]),
            allow_external_with_approval=bool(row["allow_external_with_approval"]),
            strict_ethical_marketing=bool(row["strict_ethical_marketing"]),
            updated_at=row["updated_at"],
        )

    def save_settings(self, s: MarketingAgentSettings) -> MarketingAgentSettings:
        now = s.updated_at or datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_marketing_agent_settings (
                    settings_id, enabled, prefer_local_models,
                    allow_external_with_approval, strict_ethical_marketing, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(settings_id) DO UPDATE SET
                    enabled=excluded.enabled,
                    prefer_local_models=excluded.prefer_local_models,
                    allow_external_with_approval=excluded.allow_external_with_approval,
                    strict_ethical_marketing=excluded.strict_ethical_marketing,
                    updated_at=excluded.updated_at
                """,
                (
                    s.settings_id,
                    int(s.enabled),
                    int(s.prefer_local_models),
                    int(s.allow_external_with_approval),
                    int(s.strict_ethical_marketing),
                    now,
                ),
            )
        return self.get_settings()

    def save_brand(self, b: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_brand_profiles (
                    brand_profile_id, project_id, name, mission, positioning,
                    value_proposition, voice, tone, approved_claims_json,
                    prohibited_claims_json, preferred_terms_json,
                    prohibited_terms_json, revision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    b["brand_profile_id"],
                    b["project_id"],
                    b["name"],
                    b["mission"],
                    b["positioning"],
                    b["value_proposition"],
                    b["voice"],
                    b["tone"],
                    json.dumps(b["approved_claims"]),
                    json.dumps(b["prohibited_claims"]),
                    json.dumps(b["preferred_terms"]),
                    json.dumps(b["prohibited_terms"]),
                    b["revision"],
                    b["created_at"],
                ),
            )

    def list_brands(self, project_id: str | None = None) -> list[dict[str, Any]]:
        return self._list_table("sovereign_brand_profiles", project_id)

    def save_audience(self, a: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_marketing_audiences (
                    marketing_audience_id, project_id, name, role, needs_json,
                    pain_points_json, goals_json, channels_json, region, language,
                    consent_boundaries, sensitive_targeting_state, revision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    a["marketing_audience_id"],
                    a["project_id"],
                    a["name"],
                    a["role"],
                    json.dumps(a["needs"]),
                    json.dumps(a["pain_points"]),
                    json.dumps(a["goals"]),
                    json.dumps(a["channels"]),
                    a["region"],
                    a["language"],
                    a["consent_boundaries"],
                    a["sensitive_targeting_state"],
                    a["revision"],
                    a["created_at"],
                ),
            )

    def list_audiences(self, project_id: str | None = None) -> list[dict[str, Any]]:
        return self._list_table("sovereign_marketing_audiences", project_id)

    def save_seo_audit(self, audit: dict[str, Any], findings: list[dict[str, Any]]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_seo_audits (
                    audit_id, project_id, audited_source, audit_scope,
                    pages_reviewed, crawl_limitations, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    audit["audit_id"],
                    audit["project_id"],
                    audit["audited_source"],
                    audit["audit_scope"],
                    audit["pages_reviewed"],
                    audit["crawl_limitations"],
                    audit["status"],
                    audit["created_at"],
                ),
            )
            for f in findings:
                conn.execute(
                    """
                    INSERT INTO sovereign_seo_audit_findings (
                        finding_id, audit_id, category, severity,
                        description, recommendation, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f["finding_id"],
                        f["audit_id"],
                        f["category"],
                        f["severity"],
                        f["description"],
                        f["recommendation"],
                        f["created_at"],
                    ),
                )

    def list_seo_audits(self, project_id: str | None = None) -> list[dict[str, Any]]:
        return self._list_table("sovereign_seo_audits", project_id)

    def get_seo_audit(self, audit_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            arow = conn.execute(
                "SELECT * FROM sovereign_seo_audits WHERE audit_id = ?", (audit_id,)
            ).fetchone()
            if arow is None:
                return None
            frows = conn.execute(
                "SELECT * FROM sovereign_seo_audit_findings WHERE audit_id = ?",
                (audit_id,),
            ).fetchall()
        out = dict(arow)
        out["findings"] = [dict(f) for f in frows]
        return out

    def save_keyword_plan(self, kp: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_keyword_plans (
                    keyword_plan_id, project_id, primary_topics_json, keywords_json,
                    intent, confidence, risk, revision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    kp["keyword_plan_id"],
                    kp["project_id"],
                    json.dumps(kp["primary_topics"]),
                    json.dumps(kp["keywords"]),
                    kp["intent"],
                    kp["confidence"],
                    kp["risk"],
                    kp["revision"],
                    kp["created_at"],
                ),
            )

    def list_keyword_plans(self, project_id: str | None = None) -> list[dict[str, Any]]:
        return self._list_table("sovereign_keyword_plans", project_id)

    def save_content_brief(self, cb: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_content_briefs (
                    content_brief_id, project_id, title, primary_intent,
                    primary_topic, outline_json, target_length, risk, revision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cb["content_brief_id"],
                    cb["project_id"],
                    cb["title"],
                    cb["primary_intent"],
                    cb["primary_topic"],
                    json.dumps(cb["outline"]),
                    cb["target_length"],
                    cb["risk"],
                    cb["revision"],
                    cb["created_at"],
                ),
            )

    def list_content_briefs(self, project_id: str | None = None) -> list[dict[str, Any]]:
        return self._list_table("sovereign_content_briefs", project_id)

    def save_campaign(self, c: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_campaign_briefs (
                    campaign_brief_id, project_id, campaign_name, goal, audience,
                    message, channels_json, budget_placeholder, consent_requirements,
                    risk, revision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    c["campaign_brief_id"],
                    c["project_id"],
                    c["campaign_name"],
                    c["goal"],
                    c["audience"],
                    c["message"],
                    json.dumps(c["channels"]),
                    c["budget_placeholder"],
                    c["consent_requirements"],
                    c["risk"],
                    c["revision"],
                    c["created_at"],
                ),
            )

    def list_campaigns(self, project_id: str | None = None) -> list[dict[str, Any]]:
        return self._list_table("sovereign_campaign_briefs", project_id)

    def save_calendar(self, cal: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_content_calendars (
                    content_calendar_id, project_id, period, channels_json,
                    entries_json, status, revision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cal["content_calendar_id"],
                    cal["project_id"],
                    cal["period"],
                    json.dumps(cal["channels"]),
                    json.dumps(cal["entries"]),
                    cal["status"],
                    cal["revision"],
                    cal["created_at"],
                ),
            )

    def list_calendars(self, project_id: str | None = None) -> list[dict[str, Any]]:
        return self._list_table("sovereign_content_calendars", project_id)

    def save_data_summary(self, ds: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                f"""
                INSERT INTO {_METRICS_TABLE} (
                    summary_id, project_id, source_file, data_period,
                    metrics_json, missing_values_count, live_account_connected, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ds["summary_id"],
                    ds["project_id"],
                    ds["source_file"],
                    ds["data_period"],
                    json.dumps(ds["metrics"]),
                    ds["missing_values_count"],
                    int(ds["live_account_connected"]),
                    ds["created_at"],
                ),
            )

    def list_data_summaries(self, project_id: str | None = None) -> list[dict[str, Any]]:
        return self._list_table(_METRICS_TABLE, project_id)

    def save_experiment(self, exp: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_experiment_plans (
                    experiment_plan_id, project_id, hypothesis, primary_metric,
                    guardrail_metrics_json, status, revision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    exp["experiment_plan_id"],
                    exp["project_id"],
                    exp["hypothesis"],
                    exp["primary_metric"],
                    json.dumps(exp["guardrail_metrics"]),
                    exp["status"],
                    exp["revision"],
                    exp["created_at"],
                ),
            )

    def list_experiments(self, project_id: str | None = None) -> list[dict[str, Any]]:
        return self._list_table("sovereign_experiment_plans", project_id)

    def save_review(self, rev: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_marketing_reviews (
                    review_id, artifact_id, claim_warnings_json,
                    privacy_warnings_json, ethical_warnings_json, passed, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rev["review_id"],
                    rev["artifact_id"],
                    json.dumps(rev["claim_warnings"]),
                    json.dumps(rev["privacy_warnings"]),
                    json.dumps(rev["ethical_warnings"]),
                    int(rev["passed"]),
                    rev["created_at"],
                ),
            )

    def save_export(self, exp: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_marketing_exports (
                    export_id, artifact_id, export_format, filename,
                    package_json, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    exp["export_id"],
                    exp["artifact_id"],
                    exp["export_format"],
                    exp["filename"],
                    json.dumps(exp["package"]),
                    exp["status"],
                    exp["created_at"],
                ),
            )

    def save_evaluation(
        self,
        *,
        evaluation_id: str,
        suite_name: str,
        agent_version: str,
        total_cases: int,
        passed_cases: int,
        failed_cases: int,
        metrics: dict[str, Any],
        status: str,
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_marketing_evaluations (
                    evaluation_id, suite_name, agent_version, total_cases,
                    passed_cases, failed_cases, metrics_json, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    evaluation_id,
                    suite_name,
                    agent_version,
                    total_cases,
                    passed_cases,
                    failed_cases,
                    json.dumps(metrics),
                    status,
                    now,
                ),
            )

    def _list_table(self, table: str, project_id: str | None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if project_id:
                rows = conn.execute(
                    f"SELECT * FROM {table} WHERE project_id = ? ORDER BY created_at DESC",
                    (project_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    f"SELECT * FROM {table} ORDER BY created_at DESC"
                ).fetchall()
        return [dict(r) for r in rows]
