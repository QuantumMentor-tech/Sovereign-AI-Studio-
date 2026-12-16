"""
SQLite repository for Step 68: Sovereign Research Agent.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.agents.research_agent.models import (
    ResearchAgentSettings,
    ResearchProjectRecord,
    ResearchProjectStatus,
    ResearchRiskLevel,
    ResearchType,
)
from sovereign_backend.agents.research_agent.settings import DEFAULT_RESEARCH_AGENT_SETTINGS
from sovereign_backend.database.connection import open_connection


class ResearchAgentRepository:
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
        browser_rules: dict[str, Any],
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT settings_id FROM sovereign_research_agent_settings WHERE settings_id = 'default'"
            ).fetchone()
            if row is None:
                s = DEFAULT_RESEARCH_AGENT_SETTINGS
                conn.execute(
                    """
                    INSERT INTO sovereign_research_agent_settings (
                        settings_id, enabled, allow_browser_research, prefer_local_models,
                        allow_external_with_approval, max_sources, max_pages_per_domain,
                        max_public_domains, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        s.settings_id,
                        int(s.enabled),
                        int(s.allow_browser_research),
                        int(s.prefer_local_models),
                        int(s.allow_external_with_approval),
                        s.max_sources,
                        s.max_pages_per_domain,
                        s.max_public_domains,
                        now,
                    ),
                )
            pv = conn.execute(
                "SELECT policy_version_id FROM sovereign_research_policy_versions WHERE version_tag = ?",
                (policy_version,),
            ).fetchone()
            if pv is None:
                conn.execute(
                    """
                    INSERT INTO sovereign_research_policy_versions (
                        policy_version_id, version_tag, excluded_capabilities_json,
                        browser_rules_json, created_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        f"rpv-{policy_version}",
                        policy_version,
                        json.dumps(excluded_capabilities),
                        json.dumps(browser_rules),
                        now,
                    ),
                )

    def get_settings(self) -> ResearchAgentSettings:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_research_agent_settings WHERE settings_id = 'default'"
            ).fetchone()
        if row is None:
            return DEFAULT_RESEARCH_AGENT_SETTINGS
        return ResearchAgentSettings(
            settings_id=row["settings_id"],
            enabled=bool(row["enabled"]),
            allow_browser_research=bool(row["allow_browser_research"]),
            prefer_local_models=bool(row["prefer_local_models"]),
            allow_external_with_approval=bool(row["allow_external_with_approval"]),
            max_sources=int(row["max_sources"]),
            max_pages_per_domain=int(row["max_pages_per_domain"]),
            max_public_domains=int(row["max_public_domains"]),
            updated_at=row["updated_at"],
        )

    def save_settings(self, s: ResearchAgentSettings) -> ResearchAgentSettings:
        now = s.updated_at or datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_agent_settings (
                    settings_id, enabled, allow_browser_research, prefer_local_models,
                    allow_external_with_approval, max_sources, max_pages_per_domain,
                    max_public_domains, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(settings_id) DO UPDATE SET
                    enabled=excluded.enabled,
                    allow_browser_research=excluded.allow_browser_research,
                    prefer_local_models=excluded.prefer_local_models,
                    allow_external_with_approval=excluded.allow_external_with_approval,
                    max_sources=excluded.max_sources,
                    max_pages_per_domain=excluded.max_pages_per_domain,
                    max_public_domains=excluded.max_public_domains,
                    updated_at=excluded.updated_at
                """,
                (
                    s.settings_id,
                    int(s.enabled),
                    int(s.allow_browser_research),
                    int(s.prefer_local_models),
                    int(s.allow_external_with_approval),
                    s.max_sources,
                    s.max_pages_per_domain,
                    s.max_public_domains,
                    now,
                ),
            )
        return self.get_settings()

    def create_project(
        self,
        p: ResearchProjectRecord,
        question: dict[str, Any],
        scope: dict[str, Any],
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_projects (
                    research_project_id, project_id, workspace_id, title, description,
                    research_type, risk_level, status, research_question_id,
                    citation_style, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    p.research_project_id,
                    p.project_id,
                    p.workspace_id,
                    p.title,
                    p.description,
                    p.research_type.value,
                    p.risk_level.value,
                    p.status.value,
                    p.research_question_id,
                    p.citation_style,
                    p.revision,
                    p.created_at,
                    p.updated_at,
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_research_questions (
                    research_question_id, research_project_id, question, question_type,
                    scope_summary, freshness_requirement, status, revision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    question["research_question_id"],
                    question["research_project_id"],
                    question["question"],
                    question["question_type"],
                    question["scope_summary"],
                    question["freshness_requirement"],
                    question["status"],
                    question["revision"],
                    question["created_at"],
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_research_scopes (
                    scope_id, research_project_id, topics_json, excluded_topics_json,
                    language, maximum_sources, maximum_pages_per_domain,
                    maximum_retrieval_minutes, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    scope["scope_id"],
                    scope["research_project_id"],
                    json.dumps(scope["topics"]),
                    json.dumps(scope["excluded_topics"]),
                    scope["language"],
                    scope["maximum_sources"],
                    scope["maximum_pages_per_domain"],
                    scope["maximum_retrieval_minutes"],
                    scope["created_at"],
                ),
            )

    def get_project(self, research_project_id: str) -> ResearchProjectRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_research_projects WHERE research_project_id = ?",
                (research_project_id,),
            ).fetchone()
        return self._row_to_project(row) if row else None

    def list_projects(self, project_id: str | None = None) -> list[ResearchProjectRecord]:
        with self._connect() as conn:
            if project_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_research_projects WHERE project_id = ? ORDER BY updated_at DESC",
                    (project_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_research_projects ORDER BY updated_at DESC"
                ).fetchall()
        return [self._row_to_project(r) for r in rows]

    def update_project(
        self,
        research_project_id: str,
        *,
        title: str | None = None,
        status: ResearchProjectStatus | None = None,
    ) -> ResearchProjectRecord | None:
        cur = self.get_project(research_project_id)
        if cur is None:
            return None
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_research_projects
                SET title = ?, status = ?, revision = revision + 1, updated_at = ?
                WHERE research_project_id = ?
                """,
                (
                    title if title is not None else cur.title,
                    status.value if status is not None else cur.status.value,
                    now,
                    research_project_id,
                ),
            )
        return self.get_project(research_project_id)

    def _row_to_project(self, row: sqlite3.Row) -> ResearchProjectRecord:
        return ResearchProjectRecord(
            research_project_id=row["research_project_id"],
            project_id=row["project_id"],
            workspace_id=row["workspace_id"],
            title=row["title"],
            description=row["description"],
            research_type=ResearchType(row["research_type"]),
            risk_level=ResearchRiskLevel(row["risk_level"]),
            status=ResearchProjectStatus(row["status"]),
            research_question_id=row["research_question_id"],
            citation_style=row["citation_style"],
            revision=int(row["revision"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def save_plan(self, plan: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_plans (
                    plan_id, research_project_id, local_first, steps_json, status,
                    approved_at, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(plan_id) DO UPDATE SET
                    steps_json=excluded.steps_json,
                    status=excluded.status,
                    approved_at=excluded.approved_at,
                    revision=excluded.revision,
                    updated_at=excluded.updated_at
                """,
                (
                    plan["plan_id"],
                    plan["research_project_id"],
                    int(plan["local_first"]),
                    json.dumps(plan["steps"]),
                    plan["status"],
                    plan.get("approved_at"),
                    plan["revision"],
                    plan["created_at"],
                    plan["updated_at"],
                ),
            )

    def get_plan(self, research_project_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_research_plans WHERE research_project_id = ? ORDER BY updated_at DESC LIMIT 1",
                (research_project_id,),
            ).fetchone()
        if row is None:
            return None
        d = dict(row)
        d["local_first"] = bool(d["local_first"])
        d["steps"] = json.loads(d.pop("steps_json") or "[]")
        return d

    def save_sources(self, sources: list[dict[str, Any]]) -> None:
        with self._connect() as conn:
            for s in sources:
                conn.execute(
                    """
                    INSERT INTO sovereign_research_agent_sources (
                        research_source_id, research_project_id, source_type,
                        source_category, title, publisher, authors_json, retrieved_at,
                        safe_url_display, source_revision, quality_dimensions_json,
                        freshness_state, access_state, content_digest, status, warnings_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        s["research_source_id"],
                        s["research_project_id"],
                        s["source_type"],
                        s["source_category"],
                        s["title"],
                        s["publisher"],
                        json.dumps(s["authors"]),
                        s["retrieved_at"],
                        s["safe_url_display"],
                        s["source_revision"],
                        json.dumps(s["quality_dimensions"]),
                        s["freshness_state"],
                        s["access_state"],
                        s["content_digest"],
                        s["status"],
                        json.dumps(s["warnings"]),
                    ),
                )

    def list_sources(self, research_project_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_research_agent_sources WHERE research_project_id = ?",
                (research_project_id,),
            ).fetchall()
        out: list[dict[str, Any]] = []
        for r in rows:
            d = dict(r)
            d["quality_dimensions"] = json.loads(d.pop("quality_dimensions_json") or "{}")
            d["authors"] = json.loads(d.pop("authors_json") or "[]")
            d["warnings"] = json.loads(d.pop("warnings_json") or "[]")
            out.append(d)
        return out

    def get_source(self, source_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_research_agent_sources WHERE research_source_id = ?",
                (source_id,),
            ).fetchone()
        return dict(row) if row else None

    def decide_source(self, source_id: str, decision: str, reason: str | None) -> dict[str, Any] | None:
        now = datetime.now(timezone.utc).isoformat()
        src = self.get_source(source_id)
        if src is None:
            return None
        with self._connect() as conn:
            conn.execute(
                "UPDATE sovereign_research_agent_sources SET status = ? WHERE research_source_id = ?",
                (decision, source_id),
            )
            conn.execute(
                """
                INSERT INTO sovereign_research_source_reviews (
                    source_review_id, research_source_id, research_project_id,
                    decision, reason, quality_dimensions_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"rsrev-{source_id}-{decision}",
                    source_id,
                    src["research_project_id"],
                    decision,
                    reason,
                    src["quality_dimensions_json"],
                    now,
                ),
            )
        return self.get_source(source_id)

    def save_evidence(self, ev: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_agent_evidence (
                    research_evidence_id, research_project_id, research_source_id,
                    source_revision, source_locator, evidence_type, evidence_text,
                    content_digest, claim_relevance, strength, limitations,
                    freshness_state, injection_state, accepted, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ev["research_evidence_id"],
                    ev["research_project_id"],
                    ev["research_source_id"],
                    ev["source_revision"],
                    ev["source_locator"],
                    ev["evidence_type"],
                    ev["evidence_text"],
                    ev["content_digest"],
                    ev["claim_relevance"],
                    ev["strength"],
                    ev["limitations"],
                    ev["freshness_state"],
                    ev["injection_state"],
                    int(ev["accepted"]),
                    ev["created_at"],
                ),
            )

    def list_evidence(self, research_project_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_research_agent_evidence WHERE research_project_id = ?",
                (research_project_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def save_claim(self, clm: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_claims (
                    research_claim_id, research_project_id, claim_text, claim_type,
                    importance, support_state, confidence, freshness_state, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    clm["research_claim_id"],
                    clm["research_project_id"],
                    clm["claim_text"],
                    clm["claim_type"],
                    clm["importance"],
                    clm["support_state"],
                    clm["confidence"],
                    clm["freshness_state"],
                    clm["status"],
                    clm["created_at"],
                ),
            )

    def list_claims(self, research_project_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_research_claims WHERE research_project_id = ?",
                (research_project_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def save_contradiction(self, con: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_contradictions (
                    research_contradiction_id, research_project_id, claim_id,
                    source_ids_json, evidence_ids_json, disagreement_type,
                    safe_summary, possible_causes_json, resolution_state, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    con["research_contradiction_id"],
                    con["research_project_id"],
                    con["claim_id"],
                    json.dumps(con["source_ids"]),
                    json.dumps(con["evidence_ids"]),
                    con["disagreement_type"],
                    con["safe_summary"],
                    json.dumps(con["possible_causes"]),
                    con["resolution_state"],
                    con["created_at"],
                ),
            )

    def list_contradictions(self, research_project_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_research_contradictions WHERE research_project_id = ?",
                (research_project_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def save_gap(self, gap: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_gaps (
                    research_gap_id, research_project_id, question, required_evidence,
                    reason, impact, recommended_next_step, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    gap["research_gap_id"],
                    gap["research_project_id"],
                    gap["question"],
                    gap["required_evidence"],
                    gap["reason"],
                    gap["impact"],
                    gap["recommended_next_step"],
                    gap["status"],
                    gap["created_at"],
                ),
            )

    def list_gaps(self, research_project_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_research_gaps WHERE research_project_id = ?",
                (research_project_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def save_report(self, rep: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_reports (
                    research_report_id, research_project_id, current_revision,
                    title, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    rep["research_report_id"],
                    rep["research_project_id"],
                    rep["revision"],
                    rep["title"],
                    rep["created_at"],
                    rep["updated_at"],
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_research_report_revisions (
                    report_revision_id, research_report_id, research_project_id,
                    revision_number, executive_summary, method, findings_json,
                    claims_json, contradictions_json, limitations_json, gaps_json,
                    conclusion, citations_json, content_digest, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"rreprev-{rep['research_report_id']}-1",
                    rep["research_report_id"],
                    rep["research_project_id"],
                    rep["revision"],
                    rep["executive_summary"],
                    rep["method"],
                    json.dumps(rep["findings"]),
                    json.dumps(rep["claims"]),
                    json.dumps(rep["contradictions"]),
                    json.dumps(rep["limitations"]),
                    json.dumps(rep["gaps"]),
                    rep["conclusion"],
                    json.dumps(rep["citations"]),
                    rep["content_digest"],
                    rep["created_at"],
                ),
            )

    def list_reports(self, research_project_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_research_reports WHERE research_project_id = ? ORDER BY created_at DESC",
                (research_project_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_report(self, report_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_research_reports WHERE research_report_id = ?",
                (report_id,),
            ).fetchone()
        return dict(row) if row else None

    def save_export(self, exp: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_exports (
                    export_id, research_report_id, research_project_id,
                    export_format, filename, package_json, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    exp["export_id"],
                    exp["research_report_id"],
                    exp["research_project_id"],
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
                INSERT INTO sovereign_research_evaluations (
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
