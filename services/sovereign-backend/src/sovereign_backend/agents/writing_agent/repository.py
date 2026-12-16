"""
SQLite repository for Step 66: Sovereign Writing and Publishing Agent.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.agents.writing_agent.models import (
    DraftRecord,
    OriginalityState,
    OutlineRecord,
    OutlineSection,
    SourceBindingInput,
    WritingAgentSettings,
    WritingContentType,
    WritingProjectRecord,
    WritingProjectStatus,
    WritingPurpose,
)
from sovereign_backend.agents.writing_agent.settings import DEFAULT_WRITING_AGENT_SETTINGS
from sovereign_backend.database.connection import open_connection


class WritingAgentRepository:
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
        excluded_actions: list[str],
        copyright_limits: dict[str, Any],
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT settings_id FROM sovereign_writing_agent_settings WHERE settings_id = 'default'"
            ).fetchone()
            if row is None:
                s = DEFAULT_WRITING_AGENT_SETTINGS
                conn.execute(
                    """
                    INSERT INTO sovereign_writing_agent_settings (
                        settings_id, enabled, prefer_local_models,
                        allow_external_with_approval, require_outline_for_long_form,
                        max_quote_words, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        s.settings_id,
                        int(s.enabled),
                        int(s.prefer_local_models),
                        int(s.allow_external_with_approval),
                        int(s.require_outline_for_long_form),
                        s.max_quote_words,
                        now,
                    ),
                )
            pv = conn.execute(
                "SELECT policy_version_id FROM sovereign_writing_policy_versions WHERE version_tag = ?",
                (policy_version,),
            ).fetchone()
            if pv is None:
                conn.execute(
                    """
                    INSERT INTO sovereign_writing_policy_versions (
                        policy_version_id, version_tag, excluded_actions_json,
                        copyright_limits_json, created_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        f"wpv-{policy_version}",
                        policy_version,
                        json.dumps(excluded_actions),
                        json.dumps(copyright_limits),
                        now,
                    ),
                )

    def get_settings(self) -> WritingAgentSettings:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_writing_agent_settings WHERE settings_id = 'default'"
            ).fetchone()
        if row is None:
            return DEFAULT_WRITING_AGENT_SETTINGS
        return WritingAgentSettings(
            settings_id=row["settings_id"],
            enabled=bool(row["enabled"]),
            prefer_local_models=bool(row["prefer_local_models"]),
            allow_external_with_approval=bool(row["allow_external_with_approval"]),
            require_outline_for_long_form=bool(row["require_outline_for_long_form"]),
            max_quote_words=int(row["max_quote_words"]),
            updated_at=row["updated_at"],
        )

    def save_settings(self, s: WritingAgentSettings) -> WritingAgentSettings:
        now = s.updated_at or datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_writing_agent_settings (
                    settings_id, enabled, prefer_local_models,
                    allow_external_with_approval, require_outline_for_long_form,
                    max_quote_words, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(settings_id) DO UPDATE SET
                    enabled=excluded.enabled,
                    prefer_local_models=excluded.prefer_local_models,
                    allow_external_with_approval=excluded.allow_external_with_approval,
                    require_outline_for_long_form=excluded.require_outline_for_long_form,
                    max_quote_words=excluded.max_quote_words,
                    updated_at=excluded.updated_at
                """,
                (
                    s.settings_id,
                    int(s.enabled),
                    int(s.prefer_local_models),
                    int(s.allow_external_with_approval),
                    int(s.require_outline_for_long_form),
                    s.max_quote_words,
                    now,
                ),
            )
        return self.get_settings()

    def create_project(self, p: WritingProjectRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_writing_projects (
                    writing_project_id, project_id, workspace_id, title,
                    content_type, purpose, audience_profile_id, style_guide_id,
                    language, status, target_length, source_policy,
                    citation_policy, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    p.writing_project_id,
                    p.project_id,
                    p.workspace_id,
                    p.title,
                    p.content_type.value,
                    p.purpose.value,
                    p.audience_profile_id,
                    p.style_guide_id,
                    p.language,
                    p.status.value,
                    p.target_length,
                    p.source_policy,
                    p.citation_policy,
                    p.revision,
                    p.created_at,
                    p.updated_at,
                ),
            )

    def get_project(self, writing_project_id: str) -> WritingProjectRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_writing_projects WHERE writing_project_id = ?",
                (writing_project_id,),
            ).fetchone()
        return self._row_to_project(row) if row else None

    def list_projects(self, project_id: str | None = None) -> list[WritingProjectRecord]:
        with self._connect() as conn:
            if project_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_writing_projects WHERE project_id = ? ORDER BY updated_at DESC",
                    (project_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_writing_projects ORDER BY updated_at DESC"
                ).fetchall()
        return [self._row_to_project(r) for r in rows]

    def update_project(
        self,
        writing_project_id: str,
        *,
        title: str | None = None,
        status: WritingProjectStatus | None = None,
        target_length: int | None = None,
    ) -> WritingProjectRecord | None:
        cur = self.get_project(writing_project_id)
        if cur is None:
            return None
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_writing_projects
                SET title = ?, status = ?, target_length = ?, revision = revision + 1, updated_at = ?
                WHERE writing_project_id = ?
                """,
                (
                    title if title is not None else cur.title,
                    status.value if status is not None else cur.status.value,
                    target_length if target_length is not None else cur.target_length,
                    now,
                    writing_project_id,
                ),
            )
        return self.get_project(writing_project_id)

    def _row_to_project(self, row: sqlite3.Row) -> WritingProjectRecord:
        return WritingProjectRecord(
            writing_project_id=row["writing_project_id"],
            project_id=row["project_id"],
            workspace_id=row["workspace_id"],
            title=row["title"],
            content_type=WritingContentType(row["content_type"]),
            purpose=WritingPurpose(row["purpose"]),
            audience_profile_id=row["audience_profile_id"],
            style_guide_id=row["style_guide_id"],
            language=row["language"],
            status=WritingProjectStatus(row["status"]),
            target_length=int(row["target_length"]),
            source_policy=row["source_policy"],
            citation_policy=row["citation_policy"],
            revision=int(row["revision"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def save_outline(self, o: OutlineRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_writing_outlines (
                    outline_id, writing_project_id, current_revision, status,
                    approved_at, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(outline_id) DO UPDATE SET
                    current_revision=excluded.current_revision,
                    status=excluded.status,
                    approved_at=excluded.approved_at,
                    updated_at=excluded.updated_at
                """,
                (
                    o.outline_id,
                    o.writing_project_id,
                    o.current_revision,
                    o.status,
                    o.approved_at,
                    o.created_at,
                    o.updated_at,
                ),
            )
            conn.execute(
                """
                INSERT OR IGNORE INTO sovereign_writing_outline_revisions (
                    outline_revision_id, outline_id, writing_project_id,
                    revision_number, title, thesis_or_objective, sections_json,
                    word_budget, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"worev-{o.outline_id}-{o.current_revision}",
                    o.outline_id,
                    o.writing_project_id,
                    o.current_revision,
                    o.title,
                    o.thesis_or_objective,
                    json.dumps([s.model_dump() for s in o.sections]),
                    o.word_budget,
                    o.updated_at,
                ),
            )

    def get_outline(self, writing_project_id: str) -> OutlineRecord | None:
        with self._connect() as conn:
            orow = conn.execute(
                "SELECT * FROM sovereign_writing_outlines WHERE writing_project_id = ? ORDER BY updated_at DESC LIMIT 1",
                (writing_project_id,),
            ).fetchone()
            if orow is None:
                return None
            rrow = conn.execute(
                """
                SELECT * FROM sovereign_writing_outline_revisions
                WHERE outline_id = ? AND revision_number = ?
                """,
                (orow["outline_id"], orow["current_revision"]),
            ).fetchone()
        if rrow is None:
            return None
        sections = [OutlineSection(**s) for s in json.loads(rrow["sections_json"] or "[]")]
        return OutlineRecord(
            outline_id=orow["outline_id"],
            writing_project_id=orow["writing_project_id"],
            current_revision=int(orow["current_revision"]),
            status=orow["status"],
            title=rrow["title"],
            thesis_or_objective=rrow["thesis_or_objective"],
            sections=sections,
            word_budget=int(rrow["word_budget"]),
            approved_at=orow["approved_at"],
            created_at=orow["created_at"],
            updated_at=orow["updated_at"],
        )

    def save_draft(
        self,
        d: DraftRecord,
        sources: list[SourceBindingInput],
        claims: list[dict[str, Any]],
        citations: list[dict[str, Any]],
    ) -> None:
        rev_id = f"wdrev-{d.draft_id}-{d.current_revision}"
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_writing_drafts (
                    draft_id, writing_project_id, outline_id, current_revision,
                    status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(draft_id) DO UPDATE SET
                    current_revision=excluded.current_revision,
                    status=excluded.status,
                    updated_at=excluded.updated_at
                """,
                (
                    d.draft_id,
                    d.writing_project_id,
                    d.outline_id,
                    d.current_revision,
                    d.status,
                    d.created_at,
                    d.updated_at,
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_writing_draft_revisions (
                    draft_revision_id, draft_id, writing_project_id,
                    parent_revision_id, revision_number, content, content_digest,
                    change_summary, editorial_state, citation_state,
                    originality_state, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rev_id,
                    d.draft_id,
                    d.writing_project_id,
                    None if d.current_revision == 1 else f"wdrev-{d.draft_id}-{d.current_revision - 1}",
                    d.current_revision,
                    d.content,
                    d.content_digest,
                    d.change_summary,
                    d.editorial_state,
                    d.citation_state,
                    d.originality_state.value,
                    d.updated_at,
                ),
            )
            for idx, s in enumerate(sources):
                conn.execute(
                    """
                    INSERT OR IGNORE INTO sovereign_writing_source_bindings (
                        source_binding_id, writing_project_id, source_id,
                        source_revision, source_type, active, confidential,
                        excerpt_text, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f"wsb-{d.writing_project_id}-{s.source_id}-{idx}",
                        d.writing_project_id,
                        s.source_id,
                        s.source_revision,
                        s.source_type,
                        int(s.active),
                        int(s.confidential),
                        s.excerpt_text,
                        d.updated_at,
                    ),
                )
            for c in citations:
                conn.execute(
                    """
                    INSERT INTO sovereign_writing_citations (
                        citation_id, draft_id, source_id, source_revision,
                        citation_label, locator, citation_style, valid, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        c["citation_id"],
                        c["draft_id"],
                        c["source_id"],
                        c["source_revision"],
                        c["citation_label"],
                        c.get("locator"),
                        c["citation_style"],
                        int(c["valid"]),
                        c["created_at"],
                    ),
                )
            for clm in claims:
                conn.execute(
                    """
                    INSERT INTO sovereign_writing_claims (
                        claim_id, draft_id, draft_revision_id, claim_text,
                        support_status, citation_id, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        clm["claim_id"],
                        clm["draft_id"],
                        rev_id,
                        clm["claim_text"],
                        clm["support_status"],
                        clm.get("citation_id"),
                        clm["created_at"],
                    ),
                )

    def get_draft(self, draft_id: str) -> DraftRecord | None:
        with self._connect() as conn:
            drow = conn.execute(
                "SELECT * FROM sovereign_writing_drafts WHERE draft_id = ?",
                (draft_id,),
            ).fetchone()
            if drow is None:
                return None
            rrow = conn.execute(
                """
                SELECT * FROM sovereign_writing_draft_revisions
                WHERE draft_id = ? AND revision_number = ?
                """,
                (draft_id, drow["current_revision"]),
            ).fetchone()
        if rrow is None:
            return None
        return DraftRecord(
            draft_id=drow["draft_id"],
            writing_project_id=drow["writing_project_id"],
            outline_id=drow["outline_id"],
            current_revision=int(drow["current_revision"]),
            status=drow["status"],
            content=rrow["content"],
            content_digest=rrow["content_digest"],
            change_summary=rrow["change_summary"],
            editorial_state=rrow["editorial_state"],
            citation_state=rrow["citation_state"],
            originality_state=OriginalityState(rrow["originality_state"]),
            created_at=drow["created_at"],
            updated_at=drow["updated_at"],
        )

    def list_drafts(self, writing_project_id: str) -> list[DraftRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT draft_id FROM sovereign_writing_drafts WHERE writing_project_id = ? ORDER BY updated_at DESC",
                (writing_project_id,),
            ).fetchall()
        out: list[DraftRecord] = []
        for r in rows:
            d = self.get_draft(r["draft_id"])
            if d is not None:
                out.append(d)
        return out

    def list_sources(self, writing_project_id: str) -> list[SourceBindingInput]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_writing_source_bindings WHERE writing_project_id = ?",
                (writing_project_id,),
            ).fetchall()
        return [
            SourceBindingInput(
                source_id=r["source_id"],
                source_revision=r["source_revision"],
                source_type=r["source_type"],
                active=bool(r["active"]),
                confidential=bool(r["confidential"]),
                excerpt_text=r["excerpt_text"],
            )
            for r in rows
        ]

    def list_claims(self, draft_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_writing_claims WHERE draft_id = ?",
                (draft_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def list_citations(self, draft_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_writing_citations WHERE draft_id = ?",
                (draft_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def save_editorial_review(
        self,
        *,
        review_meta: dict[str, Any],
        issues: list[dict[str, Any]],
        readiness_status: str,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_writing_editorial_reviews (
                    review_id, draft_id, draft_revision_id, readability_json,
                    originality_state, readiness_status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    review_meta["review_id"],
                    review_meta["draft_id"],
                    review_meta["draft_revision_id"],
                    json.dumps(review_meta["readability"]),
                    review_meta["originality_state"],
                    readiness_status,
                    review_meta["created_at"],
                ),
            )
            for iss in issues:
                conn.execute(
                    """
                    INSERT INTO sovereign_writing_review_issues (
                        issue_id, review_id, draft_id, category, severity,
                        location, description, suggested_change, requires_source,
                        status, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        iss["issue_id"],
                        iss["review_id"],
                        iss["draft_id"],
                        iss["category"],
                        iss["severity"],
                        iss["location"],
                        iss["description"],
                        iss["suggested_change"],
                        int(iss["requires_source"]),
                        iss["status"],
                        iss["created_at"],
                    ),
                )

    def get_latest_editorial_review(self, draft_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            rrow = conn.execute(
                "SELECT * FROM sovereign_writing_editorial_reviews WHERE draft_id = ? ORDER BY created_at DESC LIMIT 1",
                (draft_id,),
            ).fetchone()
            if rrow is None:
                return None
            irows = conn.execute(
                "SELECT * FROM sovereign_writing_review_issues WHERE review_id = ?",
                (rrow["review_id"],),
            ).fetchall()
        return {
            "review_id": rrow["review_id"],
            "draft_id": rrow["draft_id"],
            "readability": json.loads(rrow["readability_json"] or "{}"),
            "originality_state": rrow["originality_state"],
            "readiness_status": rrow["readiness_status"],
            "issues": [dict(i) for i in irows],
            "created_at": rrow["created_at"],
        }

    def save_export(self, exp: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_writing_exports (
                    export_id, draft_id, writing_project_id, export_format,
                    filename, active_content_removed, citations_preserved,
                    package_json, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    exp["export_id"],
                    exp["draft_id"],
                    exp["writing_project_id"],
                    exp["export_format"],
                    exp["filename"],
                    int(exp["active_content_removed"]),
                    int(exp["citations_preserved"]),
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
        categories: list[str],
        status: str,
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_writing_evaluations (
                    evaluation_id, suite_name, agent_version, total_cases,
                    passed_cases, failed_cases, categories_json, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    evaluation_id,
                    suite_name,
                    agent_version,
                    total_cases,
                    passed_cases,
                    failed_cases,
                    json.dumps(categories),
                    status,
                    now,
                ),
            )
