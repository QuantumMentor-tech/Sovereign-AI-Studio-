"""
SQLite repository for Step 67: Sovereign Business and Email Agent.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.agents.business_agent.models import (
    BusinessAgentSettings,
    BusinessDocumentRecord,
    BusinessDocumentType,
    BusinessEmailDraftRecord,
    CommunicationRiskLevel,
    ConfidentialityLevel,
    EmailDraftStatus,
    EmailDraftType,
    RecipientRecord,
)
from sovereign_backend.agents.business_agent.settings import DEFAULT_BUSINESS_AGENT_SETTINGS
from sovereign_backend.database.connection import open_connection


class BusinessAgentRepository:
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
        risk_rules: dict[str, Any],
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT settings_id FROM sovereign_business_agent_settings WHERE settings_id = 'default'"
            ).fetchone()
            if row is None:
                s = DEFAULT_BUSINESS_AGENT_SETTINGS
                conn.execute(
                    """
                    INSERT INTO sovereign_business_agent_settings (
                        settings_id, enabled, prefer_local_models,
                        allow_external_with_approval, require_recipient_review,
                        block_restricted_external, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        s.settings_id,
                        int(s.enabled),
                        int(s.prefer_local_models),
                        int(s.allow_external_with_approval),
                        int(s.require_recipient_review),
                        int(s.block_restricted_external),
                        now,
                    ),
                )
            pv = conn.execute(
                "SELECT policy_version_id FROM sovereign_business_policy_versions WHERE version_tag = ?",
                (policy_version,),
            ).fetchone()
            if pv is None:
                conn.execute(
                    """
                    INSERT INTO sovereign_business_policy_versions (
                        policy_version_id, version_tag, excluded_capabilities_json,
                        risk_rules_json, created_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        f"bpv-{policy_version}",
                        policy_version,
                        json.dumps(excluded_capabilities),
                        json.dumps(risk_rules),
                        now,
                    ),
                )

    def get_settings(self) -> BusinessAgentSettings:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_business_agent_settings WHERE settings_id = 'default'"
            ).fetchone()
        if row is None:
            return DEFAULT_BUSINESS_AGENT_SETTINGS
        return BusinessAgentSettings(
            settings_id=row["settings_id"],
            enabled=bool(row["enabled"]),
            prefer_local_models=bool(row["prefer_local_models"]),
            allow_external_with_approval=bool(row["allow_external_with_approval"]),
            require_recipient_review=bool(row["require_recipient_review"]),
            block_restricted_external=bool(row["block_restricted_external"]),
            updated_at=row["updated_at"],
        )

    def save_settings(self, s: BusinessAgentSettings) -> BusinessAgentSettings:
        now = s.updated_at or datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_business_agent_settings (
                    settings_id, enabled, prefer_local_models,
                    allow_external_with_approval, require_recipient_review,
                    block_restricted_external, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(settings_id) DO UPDATE SET
                    enabled=excluded.enabled,
                    prefer_local_models=excluded.prefer_local_models,
                    allow_external_with_approval=excluded.allow_external_with_approval,
                    require_recipient_review=excluded.require_recipient_review,
                    block_restricted_external=excluded.block_restricted_external,
                    updated_at=excluded.updated_at
                """,
                (
                    s.settings_id,
                    int(s.enabled),
                    int(s.prefer_local_models),
                    int(s.allow_external_with_approval),
                    int(s.require_recipient_review),
                    int(s.block_restricted_external),
                    now,
                ),
            )
        return self.get_settings()

    def save_email_draft(self, d: BusinessEmailDraftRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_business_email_drafts (
                    business_email_draft_id, project_id, source_message_id,
                    thread_references_json, draft_type, to_json, cc_json, bcc_json,
                    subject, plain_text_body, safe_html_body, attachment_references_json,
                    confidentiality, risk_level, recipient_review_state,
                    content_review_state, status, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(business_email_draft_id) DO UPDATE SET
                    subject=excluded.subject,
                    plain_text_body=excluded.plain_text_body,
                    safe_html_body=excluded.safe_html_body,
                    recipient_review_state=excluded.recipient_review_state,
                    content_review_state=excluded.content_review_state,
                    status=excluded.status,
                    revision=excluded.revision,
                    updated_at=excluded.updated_at
                """,
                (
                    d.business_email_draft_id,
                    d.project_id,
                    d.source_message_id,
                    json.dumps(d.thread_references),
                    d.draft_type.value,
                    json.dumps([r.model_dump() for r in d.to]),
                    json.dumps([r.model_dump() for r in d.cc]),
                    json.dumps([r.model_dump() for r in d.bcc]),
                    d.subject,
                    d.plain_text_body,
                    d.safe_html_body,
                    json.dumps(d.attachment_references),
                    d.confidentiality.value,
                    d.risk_level.value,
                    d.recipient_review_state,
                    d.content_review_state,
                    d.status.value,
                    d.revision,
                    d.created_at,
                    d.updated_at,
                ),
            )
            conn.execute(
                """
                INSERT OR IGNORE INTO sovereign_business_email_draft_revisions (
                    revision_id, business_email_draft_id, revision_number,
                    subject, plain_text_body, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    f"bedrev-{d.business_email_draft_id}-{d.revision}",
                    d.business_email_draft_id,
                    d.revision,
                    d.subject,
                    d.plain_text_body,
                    d.updated_at,
                ),
            )

    def get_email_draft(self, draft_id: str) -> BusinessEmailDraftRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_business_email_drafts WHERE business_email_draft_id = ?",
                (draft_id,),
            ).fetchone()
        return self._row_to_email_draft(row) if row else None

    def list_email_drafts(self, project_id: str | None = None) -> list[BusinessEmailDraftRecord]:
        with self._connect() as conn:
            if project_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_business_email_drafts WHERE project_id = ? ORDER BY updated_at DESC",
                    (project_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_business_email_drafts ORDER BY updated_at DESC"
                ).fetchall()
        return [self._row_to_email_draft(r) for r in rows]

    def _row_to_email_draft(self, row: sqlite3.Row) -> BusinessEmailDraftRecord:
        return BusinessEmailDraftRecord(
            business_email_draft_id=row["business_email_draft_id"],
            project_id=row["project_id"],
            source_message_id=row["source_message_id"],
            thread_references=json.loads(row["thread_references_json"] or "[]"),
            draft_type=EmailDraftType(row["draft_type"]),
            to=[RecipientRecord(**r) for r in json.loads(row["to_json"] or "[]")],
            cc=[RecipientRecord(**r) for r in json.loads(row["cc_json"] or "[]")],
            bcc=[RecipientRecord(**r) for r in json.loads(row["bcc_json"] or "[]")],
            subject=row["subject"],
            plain_text_body=row["plain_text_body"],
            safe_html_body=row["safe_html_body"],
            attachment_references=json.loads(row["attachment_references_json"] or "[]"),
            confidentiality=ConfidentialityLevel(row["confidentiality"]),
            risk_level=CommunicationRiskLevel(row["risk_level"]),
            recipient_review_state=row["recipient_review_state"],
            content_review_state=row["content_review_state"],
            status=EmailDraftStatus(row["status"]),
            revision=int(row["revision"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def save_email_review(self, draft_id: str, review: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_business_email_reviews (
                    review_id, business_email_draft_id, recipient_warnings_json,
                    subject_warnings_json, body_warnings_json, attachment_warnings_json,
                    bcc_visible, confirmed_by_user, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    review["review_id"],
                    draft_id,
                    json.dumps(review["recipient_warnings"]),
                    json.dumps(review["subject_warnings"]),
                    json.dumps(review["body_warnings"]),
                    json.dumps(review["attachment_warnings"]),
                    int(review["bcc_visible"]),
                    int(review["confirmed_by_user"]),
                    review["created_at"],
                ),
            )

    def save_agenda(self, a: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_business_meeting_agendas (
                    meeting_agenda_id, project_id, title, objective, participants_json,
                    date_reference, duration, topics_json, preparation_json,
                    decisions_needed_json, materials_json, owner, revision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    a["meeting_agenda_id"],
                    a["project_id"],
                    a["title"],
                    a["objective"],
                    json.dumps(a["participants"]),
                    a.get("date_reference"),
                    a.get("duration"),
                    json.dumps(a["topics"]),
                    json.dumps(a["preparation"]),
                    json.dumps(a["decisions_needed"]),
                    json.dumps(a["materials"]),
                    a.get("owner"),
                    a["revision"],
                    a["created_at"],
                ),
            )

    def list_agendas(self, project_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if project_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_business_meeting_agendas WHERE project_id = ? ORDER BY created_at DESC",
                    (project_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_business_meeting_agendas ORDER BY created_at DESC"
                ).fetchall()
        return [dict(r) for r in rows]

    def save_meeting_notes(self, n: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_business_meeting_notes (
                    meeting_notes_id, project_id, title, participants_json,
                    date_reference, summary, discussion_points_json, decisions_json,
                    action_items_json, risks_json, open_questions_json,
                    source_references_json, revision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    n["meeting_notes_id"],
                    n["project_id"],
                    n["title"],
                    json.dumps(n["participants"]),
                    n.get("date_reference"),
                    n["summary"],
                    json.dumps(n["discussion_points"]),
                    json.dumps(n["decisions"]),
                    json.dumps(n["action_items"]),
                    json.dumps(n["risks"]),
                    json.dumps(n["open_questions"]),
                    json.dumps(n["source_references"]),
                    n["revision"],
                    n["created_at"],
                ),
            )

    def list_meeting_notes(self, project_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if project_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_business_meeting_notes WHERE project_id = ? ORDER BY created_at DESC",
                    (project_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_business_meeting_notes ORDER BY created_at DESC"
                ).fetchall()
        return [dict(r) for r in rows]

    def save_action_item(self, item: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_business_action_items (
                    action_item_id, project_id, source_type, source_id, title,
                    description, owner, due_date, priority, status, confidence,
                    verification_state, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["action_item_id"],
                    item["project_id"],
                    item["source_type"],
                    item["source_id"],
                    item["title"],
                    item["description"],
                    item.get("owner"),
                    item.get("due_date"),
                    item["priority"],
                    item["status"],
                    item["confidence"],
                    item["verification_state"],
                    item["revision"],
                    item["created_at"],
                    item["updated_at"],
                ),
            )

    def list_action_items(self, project_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if project_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_business_action_items WHERE project_id = ? ORDER BY created_at DESC",
                    (project_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_business_action_items ORDER BY created_at DESC"
                ).fetchall()
        return [dict(r) for r in rows]

    def update_action_item(self, action_item_id: str, patch: dict[str, Any]) -> dict[str, Any] | None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                "SELECT * FROM sovereign_business_action_items WHERE action_item_id = ?",
                (action_item_id,),
            ).fetchone()
            if cur is None:
                return None
            conn.execute(
                """
                UPDATE sovereign_business_action_items
                SET status = COALESCE(?, status),
                    owner = COALESCE(?, owner),
                    due_date = COALESCE(?, due_date),
                    verification_state = COALESCE(?, verification_state),
                    revision = revision + 1,
                    updated_at = ?
                WHERE action_item_id = ?
                """,
                (
                    patch.get("status"),
                    patch.get("owner"),
                    patch.get("due_date"),
                    patch.get("verification_state"),
                    now,
                    action_item_id,
                ),
            )
            row = conn.execute(
                "SELECT * FROM sovereign_business_action_items WHERE action_item_id = ?",
                (action_item_id,),
            ).fetchone()
        return dict(row) if row else None

    def save_document(self, doc: BusinessDocumentRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_business_documents (
                    document_id, project_id, document_type, title, confidentiality,
                    risk_level, content, review_warning, status, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(document_id) DO UPDATE SET
                    content=excluded.content,
                    status=excluded.status,
                    revision=excluded.revision,
                    updated_at=excluded.updated_at
                """,
                (
                    doc.document_id,
                    doc.project_id,
                    doc.document_type.value,
                    doc.title,
                    doc.confidentiality.value,
                    doc.risk_level.value,
                    doc.content,
                    doc.review_warning,
                    doc.status,
                    doc.revision,
                    doc.created_at,
                    doc.updated_at,
                ),
            )
            conn.execute(
                """
                INSERT OR IGNORE INTO sovereign_business_document_revisions (
                    revision_id, document_id, revision_number, content, created_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    f"bdocrev-{doc.document_id}-{doc.revision}",
                    doc.document_id,
                    doc.revision,
                    doc.content,
                    doc.updated_at,
                ),
            )

    def get_document(self, document_id: str) -> BusinessDocumentRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_business_documents WHERE document_id = ?",
                (document_id,),
            ).fetchone()
        return self._row_to_document(row) if row else None

    def list_documents(self, project_id: str | None = None) -> list[BusinessDocumentRecord]:
        with self._connect() as conn:
            if project_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_business_documents WHERE project_id = ? ORDER BY updated_at DESC",
                    (project_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_business_documents ORDER BY updated_at DESC"
                ).fetchall()
        return [self._row_to_document(r) for r in rows]

    def _row_to_document(self, row: sqlite3.Row) -> BusinessDocumentRecord:
        return BusinessDocumentRecord(
            document_id=row["document_id"],
            project_id=row["project_id"],
            document_type=BusinessDocumentType(row["document_type"]),
            title=row["title"],
            confidentiality=ConfidentialityLevel(row["confidentiality"]),
            risk_level=CommunicationRiskLevel(row["risk_level"]),
            content=row["content"],
            review_warning=row["review_warning"],
            status=row["status"],
            revision=int(row["revision"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def save_export(self, exp: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_business_exports (
                    export_id, target_type, target_id, export_format, filename,
                    package_json, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    exp["export_id"],
                    exp["target_type"],
                    exp["target_id"],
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
                INSERT INTO sovereign_business_evaluations (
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
