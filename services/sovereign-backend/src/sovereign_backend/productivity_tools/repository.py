"""
SQLite repository for Step 56: Document, Spreadsheet, Email, Data, Draft,
and Transformation records.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.database.connection import open_connection


class ProductivityToolsRepository:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with open_connection(self.db_path) as conn:
            yield conn

    # ── Documents ────────────────────────────────────────────────────────────

    def save_document(self, rec: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_document_records (
                    document_id, workspace_root_id, safe_filename, declared_format,
                    detected_format, capability_state, title, author, page_count,
                    section_count, paragraph_count, table_count, link_count,
                    extraction_confidence, content_digest, warnings_json, preview_json,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["document_id"], rec["workspace_root_id"], rec["safe_filename"],
                    rec["declared_format"], rec["detected_format"], rec["capability_state"],
                    rec["title"], rec["author"], rec["page_count"], rec["section_count"],
                    rec["paragraph_count"], rec["table_count"], rec["link_count"],
                    rec["extraction_confidence"], rec["content_digest"],
                    json.dumps(rec["warnings"]), json.dumps(rec["preview"]),
                    rec["created_at"], rec["updated_at"],
                ),
            )
            conn.commit()

    def list_documents(self, *, workspace_root_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if workspace_root_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_document_records WHERE workspace_root_id = ? ORDER BY created_at DESC LIMIT 100",
                    (workspace_root_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_document_records ORDER BY created_at DESC LIMIT 100"
                ).fetchall()
            return [self._row_to_doc(r) for r in rows]

    def get_document(self, document_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_document_records WHERE document_id = ?",
                (document_id,),
            ).fetchone()
            return self._row_to_doc(r) if r else None

    # ── Spreadsheets ─────────────────────────────────────────────────────────

    def save_spreadsheet(self, rec: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_spreadsheet_records (
                    workbook_id, workspace_root_id, safe_filename, format,
                    worksheet_count, formula_count, external_link_count,
                    macro_state, calculation_state, content_digest, warnings_json,
                    preview_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["workbook_id"], rec["workspace_root_id"], rec["safe_filename"],
                    rec["format"], rec["worksheet_count"], rec["formula_count"],
                    rec["external_link_count"], rec["macro_state"], rec["calculation_state"],
                    rec["content_digest"], json.dumps(rec["warnings"]),
                    json.dumps(rec["worksheets"]), rec["created_at"], rec["updated_at"],
                ),
            )
            conn.commit()

    def list_spreadsheets(self, *, workspace_root_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if workspace_root_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_spreadsheet_records WHERE workspace_root_id = ? ORDER BY created_at DESC LIMIT 100",
                    (workspace_root_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_spreadsheet_records ORDER BY created_at DESC LIMIT 100"
                ).fetchall()
            return [self._row_to_sheet(r) for r in rows]

    def get_spreadsheet(self, workbook_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_spreadsheet_records WHERE workbook_id = ?",
                (workbook_id,),
            ).fetchone()
            return self._row_to_sheet(r) if r else None

    # ── Email Messages & Drafts ──────────────────────────────────────────────

    def save_email_message(self, rec: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_email_message_records (
                    email_message_id, workspace_root_id, safe_filename, message_id_header,
                    from_addr, to_json, cc_json, subject, sent_at, html_body_state,
                    attachment_count, attachments_json, security_warnings_json,
                    sanitized_preview_text, content_digest, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["email_message_id"], rec.get("workspace_root_id"), rec["safe_filename"],
                    rec["message_id_header"], rec["from_addr"], json.dumps(rec["to"]),
                    json.dumps(rec["cc"]), rec["subject"], rec["sent_at"],
                    rec["html_body_state"], rec["attachment_count"],
                    json.dumps(rec["attachments"]), json.dumps(rec["security_warnings"]),
                    rec["sanitized_preview_text"], rec["content_digest"], rec["created_at"],
                ),
            )
            conn.commit()

    def list_email_messages(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_email_message_records ORDER BY created_at DESC LIMIT 100"
            ).fetchall()
            return [self._row_to_email(r) for r in rows]

    def get_email_message(self, message_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_email_message_records WHERE email_message_id = ?",
                (message_id,),
            ).fetchone()
            return self._row_to_email(r) if r else None

    def save_email_draft(self, rec: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_email_drafts (
                    draft_id, in_reply_to, references_json, to_json, cc_json, bcc_json,
                    subject, plain_text_body, html_body, attachment_refs_json,
                    security_warnings_json, status, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["draft_id"], rec.get("in_reply_to"), json.dumps(rec.get("references", [])),
                    json.dumps(rec["to"]), json.dumps(rec["cc"]), json.dumps(rec["bcc"]),
                    rec["subject"], rec["plain_text_body"], rec.get("html_body"),
                    json.dumps(rec.get("attachment_references", [])),
                    json.dumps(rec["security_warnings"]), rec["status"], rec["revision"],
                    rec["created_at"], rec["updated_at"],
                ),
            )
            conn.commit()

    def update_email_draft(self, draft_id: str, *, expected_revision: int, updates: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_email_drafts
                SET to_json = ?, cc_json = ?, bcc_json = ?, subject = ?, plain_text_body = ?,
                    security_warnings_json = ?, revision = revision + 1, updated_at = ?
                WHERE draft_id = ? AND revision = ?
                """,
                (
                    json.dumps(updates["to"]),
                    json.dumps(updates["cc"]),
                    json.dumps(updates["bcc"]),
                    updates["subject"],
                    updates["plain_text_body"],
                    json.dumps(updates["security_warnings"]),
                    updates["updated_at"],
                    draft_id,
                    expected_revision,
                ),
            )
            if (cur.rowcount or 0) == 0:
                raise ValueError("Email draft revision conflict or not found.")
            conn.commit()
        res = self.get_email_draft(draft_id)
        assert res is not None
        return res

    def list_email_drafts(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_email_drafts ORDER BY updated_at DESC LIMIT 100"
            ).fetchall()
            return [self._row_to_draft(r) for r in rows]

    def get_email_draft(self, draft_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_email_drafts WHERE draft_id = ?",
                (draft_id,),
            ).fetchone()
            return self._row_to_draft(r) if r else None

    # ── Data Profiles ────────────────────────────────────────────────────────

    def save_data_profile(self, rec: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_data_profiles (
                    profile_id, workspace_root_id, safe_filename, format,
                    record_count, field_count, schema_json, null_counts_json,
                    duplicate_count, validation_warnings_json, content_digest,
                    profile_revision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["profile_id"], rec["workspace_root_id"], rec["safe_filename"],
                    rec["format"], rec["record_count"], rec["field_count"],
                    json.dumps(rec["schema"]), json.dumps(rec["null_counts"]),
                    rec["duplicate_count"], json.dumps(rec["validation_warnings"]),
                    rec["content_digest"], rec["profile_revision"], rec["created_at"],
                ),
            )
            conn.commit()

    def list_data_profiles(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_data_profiles ORDER BY created_at DESC LIMIT 100"
            ).fetchall()
            return [self._row_to_profile(r) for r in rows]

    def get_data_profile(self, profile_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_data_profiles WHERE profile_id = ?",
                (profile_id,),
            ).fetchone()
            return self._row_to_profile(r) if r else None

    # ── Transformations ──────────────────────────────────────────────────────

    def save_transformation(self, rec: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_productivity_transformations (
                    transformation_id, workspace_root_id, target_relative_path, category,
                    target_format, operations_json, safe_preview_json, content_digest,
                    estimated_output_size, warnings_json, state, workspace_proposal_id,
                    expires_at, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["transformation_id"], rec["workspace_root_id"], rec["target_relative_path"],
                    rec["category"], rec["target_format"], json.dumps(rec["operations"]),
                    json.dumps(rec["safe_preview"]), rec["content_digest"],
                    rec["estimated_output_size"], json.dumps(rec["warnings"]),
                    rec["state"], rec.get("workspace_proposal_id"), rec["expires_at"],
                    rec["revision"], rec["created_at"], rec["updated_at"],
                ),
            )
            conn.commit()

    def list_transformations(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_productivity_transformations ORDER BY created_at DESC LIMIT 100"
            ).fetchall()
            return [self._row_to_transform(r) for r in rows]

    def get_transformation(self, transformation_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_productivity_transformations WHERE transformation_id = ?",
                (transformation_id,),
            ).fetchone()
            return self._row_to_transform(r) if r else None

    def update_transformation_state(
        self,
        transformation_id: str,
        *,
        state: str,
        expected_revision: int,
        updated_at: str,
        workspace_proposal_id: str | None = None,
    ) -> dict[str, Any]:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_productivity_transformations
                SET state = ?, workspace_proposal_id = COALESCE(?, workspace_proposal_id),
                    revision = revision + 1, updated_at = ?
                WHERE transformation_id = ? AND revision = ?
                """,
                (state, workspace_proposal_id, updated_at, transformation_id, expected_revision),
            )
            if (cur.rowcount or 0) == 0:
                raise ValueError("Transformation revision conflict or not found.")
            conn.commit()
        res = self.get_transformation(transformation_id)
        assert res is not None
        return res

    # ── Row Mappers ──────────────────────────────────────────────────────────

    @staticmethod
    def _row_to_doc(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "document_id": r["document_id"],
            "workspace_root_id": r["workspace_root_id"],
            "safe_filename": r["safe_filename"],
            "declared_format": r["declared_format"],
            "detected_format": r["detected_format"],
            "capability_state": r["capability_state"],
            "title": r["title"],
            "author": r["author"],
            "page_count": r["page_count"],
            "section_count": r["section_count"],
            "paragraph_count": r["paragraph_count"],
            "table_count": r["table_count"],
            "link_count": r["link_count"],
            "extraction_confidence": r["extraction_confidence"],
            "content_digest": r["content_digest"],
            "warnings": json.loads(r["warnings_json"]),
            "preview": json.loads(r["preview_json"]),
            "created_at": r["created_at"],
            "updated_at": r["updated_at"],
        }

    @staticmethod
    def _row_to_sheet(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "workbook_id": r["workbook_id"],
            "workspace_root_id": r["workspace_root_id"],
            "safe_filename": r["safe_filename"],
            "format": r["format"],
            "worksheet_count": r["worksheet_count"],
            "formula_count": r["formula_count"],
            "external_link_count": r["external_link_count"],
            "macro_state": r["macro_state"],
            "calculation_state": r["calculation_state"],
            "content_digest": r["content_digest"],
            "warnings": json.loads(r["warnings_json"]),
            "worksheets": json.loads(r["preview_json"]),
            "created_at": r["created_at"],
            "updated_at": r["updated_at"],
        }

    @staticmethod
    def _row_to_email(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "email_message_id": r["email_message_id"],
            "workspace_root_id": r["workspace_root_id"],
            "safe_filename": r["safe_filename"],
            "message_id_header": r["message_id_header"],
            "from_addr": r["from_addr"],
            "to": json.loads(r["to_json"]),
            "cc": json.loads(r["cc_json"]),
            "subject": r["subject"],
            "sent_at": r["sent_at"],
            "html_body_state": r["html_body_state"],
            "attachment_count": r["attachment_count"],
            "attachments": json.loads(r["attachments_json"]),
            "security_warnings": json.loads(r["security_warnings_json"]),
            "sanitized_preview_text": r["sanitized_preview_text"],
            "content_digest": r["content_digest"],
            "created_at": r["created_at"],
        }

    @staticmethod
    def _row_to_draft(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "draft_id": r["draft_id"],
            "in_reply_to": r["in_reply_to"],
            "references": json.loads(r["references_json"]),
            "to": json.loads(r["to_json"]),
            "cc": json.loads(r["cc_json"]),
            "bcc": json.loads(r["bcc_json"]),
            "subject": r["subject"],
            "plain_text_body": r["plain_text_body"],
            "html_body": r["html_body"],
            "attachment_references": json.loads(r["attachment_refs_json"]),
            "security_warnings": json.loads(r["security_warnings_json"]),
            "status": r["status"],
            "revision": r["revision"],
            "created_at": r["created_at"],
            "updated_at": r["updated_at"],
        }

    @staticmethod
    def _row_to_profile(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "profile_id": r["profile_id"],
            "workspace_root_id": r["workspace_root_id"],
            "safe_filename": r["safe_filename"],
            "format": r["format"],
            "record_count": r["record_count"],
            "field_count": r["field_count"],
            "schema": json.loads(r["schema_json"]),
            "null_counts": json.loads(r["null_counts_json"]),
            "duplicate_count": r["duplicate_count"],
            "validation_warnings": json.loads(r["validation_warnings_json"]),
            "content_digest": r["content_digest"],
            "profile_revision": r["profile_revision"],
            "created_at": r["created_at"],
        }

    @staticmethod
    def _row_to_transform(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "transformation_id": r["transformation_id"],
            "workspace_root_id": r["workspace_root_id"],
            "target_relative_path": r["target_relative_path"],
            "category": r["category"],
            "target_format": r["target_format"],
            "operations": json.loads(r["operations_json"]),
            "safe_preview": json.loads(r["safe_preview_json"]),
            "content_digest": r["content_digest"],
            "estimated_output_size": r["estimated_output_size"],
            "warnings": json.loads(r["warnings_json"]),
            "state": r["state"],
            "workspace_proposal_id": r["workspace_proposal_id"],
            "expires_at": r["expires_at"],
            "revision": r["revision"],
            "created_at": r["created_at"],
            "updated_at": r["updated_at"],
        }
