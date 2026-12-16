"""
SQLite repository for Step 61: Local Document Ingestion and Knowledge Collections.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.database.connection import open_connection
from sovereign_backend.knowledge.models import KNOWLEDGE_POLICY_VERSION, NORMALIZATION_VERSION, utc_now_iso


class KnowledgeRepository:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with open_connection(self.db_path) as conn:
            yield conn
            conn.commit()

    def ensure_policy_version(self) -> None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT policy_version_id FROM sovereign_knowledge_policy_versions WHERE version = ?",
                (KNOWLEDGE_POLICY_VERSION,),
            ).fetchone()
            if row is None:
                conn.execute(
                    "INSERT INTO sovereign_knowledge_policy_versions (policy_version_id, version, created_at) VALUES (?, ?, ?)",
                    (str(uuid.uuid4()), KNOWLEDGE_POLICY_VERSION, utc_now_iso()),
                )

    # ── Collections ──────────────────────────────────────────────────────────

    def create_collection(
        self,
        *,
        name: str,
        description: str,
        scope: str,
        project_id: str | None,
        workspace_id: str | None,
    ) -> dict[str, Any]:
        cid = f"kcol_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_knowledge_collections (
                    knowledge_collection_id, project_id, workspace_id, name, description,
                    scope, status, source_count, document_count, section_count, table_count,
                    total_normalized_characters, revision, created_at, updated_at, archived_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'active', 0, 0, 0, 0, 0, 1, ?, ?, NULL)
                """,
                (cid, project_id, workspace_id, name, description, scope, now, now),
            )
            conn.execute(
                """
                INSERT INTO sovereign_knowledge_collection_settings (
                    knowledge_collection_id, privacy_level, allow_external_transfer,
                    retention_days, require_ingestion_review, revision, updated_at
                ) VALUES (?, 'private', 0, 365, 1, 1, ?)
                """,
                (cid, now),
            )
        return self.get_collection(cid)  # type: ignore[return-value]

    def get_collection(self, collection_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_knowledge_collections WHERE knowledge_collection_id = ?",
                (collection_id,),
            ).fetchone()
            return dict(row) if row else None

    def list_collections(
        self,
        *,
        project_id: str | None = None,
        scope: str | None = None,
        status: str | None = None,
    ) -> list[dict[str, Any]]:
        clauses = ["status != 'deleted'"]
        params: list[Any] = []
        if project_id:
            clauses.append("project_id = ?")
            params.append(project_id)
        if scope:
            clauses.append("scope = ?")
            params.append(scope)
        if status:
            clauses.append("status = ?")
            params.append(status)
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM sovereign_knowledge_collections WHERE {' AND '.join(clauses)} ORDER BY updated_at DESC",
                tuple(params),
            ).fetchall()
            return [dict(r) for r in rows]

    def update_collection(self, collection_id: str, **fields: Any) -> dict[str, Any]:
        cur = self.get_collection(collection_id)
        if cur is None:
            raise KeyError(f"Collection '{collection_id}' not found.")
        now = utc_now_iso()
        new_status = fields.get("status", cur["status"])
        archived_at = now if new_status == "archived" else (None if new_status == "active" else cur["archived_at"])
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_knowledge_collections
                SET name = ?, description = ?, status = ?, archived_at = ?, revision = ?, updated_at = ?
                WHERE knowledge_collection_id = ?
                """,
                (
                    fields.get("name", cur["name"]),
                    fields.get("description", cur["description"]),
                    new_status,
                    archived_at,
                    int(cur["revision"]) + 1,
                    now,
                    collection_id,
                ),
            )
        return self.get_collection(collection_id)  # type: ignore[return-value]

    def refresh_collection_counts(self, collection_id: str) -> None:
        now = utc_now_iso()
        with self._connect() as conn:
            src_cnt = conn.execute(
                "SELECT COUNT(*) AS c FROM sovereign_knowledge_sources WHERE knowledge_collection_id = ? AND status NOT IN ('removed', 'deleted')",
                (collection_id,),
            ).fetchone()["c"]
            doc_cnt = conn.execute(
                "SELECT COUNT(DISTINCT d.source_id) AS c FROM sovereign_normalized_documents d JOIN sovereign_knowledge_sources s ON d.source_revision_id = s.active_revision_id WHERE d.knowledge_collection_id = ? AND s.status = 'ingested'",
                (collection_id,),
            ).fetchone()["c"]
            sec_row = conn.execute(
                "SELECT COUNT(*) AS c, COALESCE(SUM(sec.character_count), 0) AS chars FROM sovereign_knowledge_sections sec JOIN sovereign_knowledge_sources s ON sec.source_revision_id = s.active_revision_id WHERE sec.knowledge_collection_id = ? AND s.status = 'ingested'",
                (collection_id,),
            ).fetchone()
            tbl_cnt = conn.execute(
                "SELECT COUNT(*) AS c FROM sovereign_knowledge_tables tbl JOIN sovereign_knowledge_sources s ON tbl.source_revision_id = s.active_revision_id WHERE tbl.knowledge_collection_id = ? AND s.status = 'ingested'",
                (collection_id,),
            ).fetchone()["c"]
            conn.execute(
                """
                UPDATE sovereign_knowledge_collections
                SET source_count = ?, document_count = ?, section_count = ?, table_count = ?,
                    total_normalized_characters = ?, updated_at = ?
                WHERE knowledge_collection_id = ?
                """,
                (src_cnt, doc_cnt, sec_row["c"], tbl_cnt, sec_row["chars"], now, collection_id),
            )

    def delete_collection_content(self, collection_id: str) -> None:
        now = utc_now_iso()
        with self._connect() as conn:
            tbl_ids = [
                r["knowledge_table_id"]
                for r in conn.execute(
                    "SELECT knowledge_table_id FROM sovereign_knowledge_tables WHERE knowledge_collection_id = ?",
                    (collection_id,),
                ).fetchall()
            ]
            if tbl_ids:
                ph = ",".join("?" for _ in tbl_ids)
                conn.execute(f"DELETE FROM sovereign_knowledge_table_rows WHERE knowledge_table_id IN ({ph})", tuple(tbl_ids))
            conn.execute("DELETE FROM sovereign_knowledge_tables WHERE knowledge_collection_id = ?", (collection_id,))
            conn.execute("DELETE FROM sovereign_knowledge_sections WHERE knowledge_collection_id = ?", (collection_id,))
            conn.execute("DELETE FROM sovereign_normalized_documents WHERE knowledge_collection_id = ?", (collection_id,))
            conn.execute(
                "UPDATE sovereign_knowledge_sources SET status = 'deleted', updated_at = ? WHERE knowledge_collection_id = ?",
                (now, collection_id),
            )
            conn.execute(
                """
                UPDATE sovereign_knowledge_collections
                SET status = 'deleted', source_count = 0, document_count = 0, section_count = 0,
                    table_count = 0, total_normalized_characters = 0, updated_at = ?
                WHERE knowledge_collection_id = ?
                """,
                (now, collection_id),
            )

    # ── Sources & Validations ────────────────────────────────────────────────

    def create_source(self, **kwargs: Any) -> dict[str, Any]:
        sid = f"ksrc_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_knowledge_sources (
                    source_id, knowledge_collection_id, project_id, workspace_id,
                    source_type, safe_name, detected_format, size_bytes, source_digest,
                    active_revision_id, status, duplicate_state, sensitivity_label,
                    has_credentials, source_ref_token, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?, ?, ?, ?, 1, ?, ?)
                """,
                (
                    sid, kwargs["knowledge_collection_id"], kwargs.get("project_id"),
                    kwargs.get("workspace_id"), kwargs["source_type"], kwargs["safe_name"],
                    kwargs["detected_format"], kwargs["size_bytes"], kwargs["source_digest"],
                    kwargs.get("status", "ready"), kwargs.get("duplicate_state", "unique"),
                    kwargs.get("sensitivity_label", "internal"), 1 if kwargs.get("has_credentials") else 0,
                    kwargs.get("source_ref_token"), now, now,
                ),
            )
        self.refresh_collection_counts(kwargs["knowledge_collection_id"])
        return self.get_source(sid)  # type: ignore[return-value]

    def get_source(self, source_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_knowledge_sources WHERE source_id = ?",
                (source_id,),
            ).fetchone()
            if not row:
                return None
            d = dict(row)
            d["has_credentials"] = bool(d["has_credentials"])
            return d

    def list_sources(self, collection_id: str, *, status: str | None = None) -> list[dict[str, Any]]:
        clauses = ["knowledge_collection_id = ?", "status != 'deleted'"]
        params: list[Any] = [collection_id]
        if status:
            clauses.append("status = ?")
            params.append(status)
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM sovereign_knowledge_sources WHERE {' AND '.join(clauses)} ORDER BY updated_at DESC",
                tuple(params),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["has_credentials"] = bool(d["has_credentials"])
                out.append(d)
            return out

    def update_source(self, source_id: str, **fields: Any) -> dict[str, Any]:
        cur = self.get_source(source_id)
        if cur is None:
            raise KeyError(f"Source '{source_id}' not found.")
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_knowledge_sources
                SET status = ?, source_digest = ?, size_bytes = ?, active_revision_id = ?,
                    duplicate_state = ?, has_credentials = ?, revision = ?, updated_at = ?
                WHERE source_id = ?
                """,
                (
                    fields.get("status", cur["status"]),
                    fields.get("source_digest", cur["source_digest"]),
                    fields.get("size_bytes", cur["size_bytes"]),
                    fields.get("active_revision_id", cur["active_revision_id"]),
                    fields.get("duplicate_state", cur["duplicate_state"]),
                    1 if fields.get("has_credentials", cur["has_credentials"]) else 0,
                    int(cur["revision"]) + 1,
                    now,
                    source_id,
                ),
            )
        self.refresh_collection_counts(cur["knowledge_collection_id"])
        return self.get_source(source_id)  # type: ignore[return-value]

    def record_validation(self, **kwargs: Any) -> dict[str, Any]:
        vid = f"kval_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_ingestion_validations (
                    validation_id, source_id, detected_format, valid, active_content_blocked,
                    has_credentials, warnings_json, errors_json, validated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    vid, kwargs["source_id"], kwargs["detected_format"],
                    1 if kwargs["valid"] else 0, 1 if kwargs["active_content_blocked"] else 0,
                    1 if kwargs["has_credentials"] else 0,
                    json.dumps(kwargs.get("warnings") or []),
                    json.dumps(kwargs.get("errors") or []), now,
                ),
            )
            row = conn.execute("SELECT * FROM sovereign_ingestion_validations WHERE validation_id = ?", (vid,)).fetchone()
            d = dict(row)
            d["valid"] = bool(d["valid"])
            d["active_content_blocked"] = bool(d["active_content_blocked"])
            d["has_credentials"] = bool(d["has_credentials"])
            d["warnings"] = json.loads(d.pop("warnings_json", "[]"))
            d["errors"] = json.loads(d.pop("errors_json", "[]"))
            return d

    # ── Revisions, Normalized Docs, Sections, Tables ─────────────────────────

    def create_revision(self, **kwargs: Any) -> dict[str, Any]:
        rid = f"krev_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            max_row = conn.execute(
                "SELECT COALESCE(MAX(revision_number), 0) AS m FROM sovereign_knowledge_source_revisions WHERE source_id = ?",
                (kwargs["source_id"],),
            ).fetchone()
            next_num = int(max_row["m"]) + 1
            conn.execute(
                """
                INSERT INTO sovereign_knowledge_source_revisions (
                    source_revision_id, source_id, knowledge_collection_id, revision_number,
                    source_digest, normalized_digest, format, size_bytes, validation_state,
                    ingestion_state, normalization_version, index_stale, created_at, superseded_at
                ) VALUES (?, ?, ?, ?, ?, '', ?, ?, 'valid', 'ingesting', ?, 1, ?, NULL)
                """,
                (
                    rid, kwargs["source_id"], kwargs["knowledge_collection_id"], next_num,
                    kwargs["source_digest"], kwargs["format"], kwargs["size_bytes"],
                    NORMALIZATION_VERSION, now,
                ),
            )
        return self.get_revision(rid)  # type: ignore[return-value]

    def get_revision(self, revision_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_knowledge_source_revisions WHERE source_revision_id = ?",
                (revision_id,),
            ).fetchone()
            if not row:
                return None
            d = dict(row)
            d["index_stale"] = bool(d["index_stale"])
            return d

    def list_revisions(self, source_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_knowledge_source_revisions WHERE source_id = ? ORDER BY revision_number DESC",
                (source_id,),
            ).fetchall()
            return [{**dict(r), "index_stale": bool(r["index_stale"])} for r in rows]

    def list_collection_revisions(self, collection_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_knowledge_source_revisions WHERE knowledge_collection_id = ? ORDER BY created_at DESC",
                (collection_id,),
            ).fetchall()
            return [{**dict(r), "index_stale": bool(r["index_stale"])} for r in rows]

    def persist_ingestion_artifacts(
        self,
        *,
        source_id: str,
        revision_id: str,
        collection_id: str,
        prior_revision_id: str | None,
        doc_payload: dict[str, Any],
    ) -> dict[str, Any]:
        doc_id = f"kdoc_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        sections = doc_payload["sections"]
        tables = doc_payload["tables"]
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_normalized_documents (
                    normalized_document_id, source_id, source_revision_id, knowledge_collection_id,
                    format, title, author, language, created_at, modified_at, page_count,
                    worksheet_count, section_count, table_count, normalized_character_count,
                    normalization_version, content_digest, warnings_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    doc_id, source_id, revision_id, collection_id,
                    doc_payload["format"], doc_payload["title"], doc_payload.get("author"),
                    doc_payload.get("language"), now, doc_payload["page_count"],
                    doc_payload["worksheet_count"], len(sections), len(tables),
                    doc_payload["total_chars"], doc_payload["normalization_version"],
                    doc_payload["normalized_digest"], json.dumps(doc_payload["warnings"]),
                ),
            )
            for sec in sections:
                sec_id = f"ksec_{uuid.uuid4().hex[:16]}"
                conn.execute(
                    """
                    INSERT INTO sovereign_knowledge_sections (
                        knowledge_section_id, normalized_document_id, source_revision_id,
                        knowledge_collection_id, parent_section_id, section_index, section_type,
                        heading, normalized_text, source_locator_json, character_count,
                        content_digest, created_at
                    ) VALUES (?, ?, ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        sec_id, doc_id, revision_id, collection_id,
                        sec["section_index"], sec["section_type"], sec["heading"],
                        sec["normalized_text"], json.dumps(sec["source_locator"]),
                        sec["character_count"], sec["content_digest"], now,
                    ),
                )
            for tbl in tables:
                tbl_id = f"ktbl_{uuid.uuid4().hex[:16]}"
                conn.execute(
                    """
                    INSERT INTO sovereign_knowledge_tables (
                        knowledge_table_id, normalized_document_id, source_revision_id,
                        knowledge_collection_id, section_id, table_index, title,
                        column_headers_json, row_count, column_count, preview_rows_json,
                        source_locator_json, content_digest, created_at
                    ) VALUES (?, ?, ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        tbl_id, doc_id, revision_id, collection_id, tbl["table_index"],
                        tbl["title"], json.dumps(tbl["column_headers"]), tbl["row_count"],
                        tbl["column_count"], json.dumps(tbl["preview_rows"]),
                        json.dumps(tbl["source_locator"]), tbl["content_digest"], now,
                    ),
                )
                for r_idx, row_vals in enumerate(tbl["rows"]):
                    has_f = 1 if tbl["formula_flags"][r_idx] else 0
                    conn.execute(
                        "INSERT INTO sovereign_knowledge_table_rows (table_row_id, knowledge_table_id, row_index, cells_json, has_formula) VALUES (?, ?, ?, ?, ?)",
                        (f"krow_{uuid.uuid4().hex[:16]}", tbl_id, r_idx, json.dumps(row_vals), has_f),
                    )
            if prior_revision_id:
                conn.execute(
                    "UPDATE sovereign_knowledge_source_revisions SET superseded_at = ?, index_stale = 1 WHERE source_revision_id = ?",
                    (now, prior_revision_id),
                )
            conn.execute(
                "UPDATE sovereign_knowledge_source_revisions SET normalized_digest = ?, ingestion_state = 'completed', index_stale = 1 WHERE source_revision_id = ?",
                (doc_payload["normalized_digest"], revision_id),
            )
            conn.execute(
                "UPDATE sovereign_knowledge_sources SET active_revision_id = ?, status = 'ingested', has_credentials = ?, updated_at = ? WHERE source_id = ?",
                (revision_id, 1 if doc_payload["has_credentials"] else 0, now, source_id),
            )
        self.refresh_collection_counts(collection_id)
        return self.get_revision(revision_id)  # type: ignore[return-value]

    def cleanup_incomplete_revision(self, revision_id: str) -> None:
        with self._connect() as conn:
            tbl_ids = [
                r["knowledge_table_id"]
                for r in conn.execute(
                    "SELECT knowledge_table_id FROM sovereign_knowledge_tables WHERE source_revision_id = ?",
                    (revision_id,),
                ).fetchall()
            ]
            if tbl_ids:
                ph = ",".join("?" for _ in tbl_ids)
                conn.execute(f"DELETE FROM sovereign_knowledge_table_rows WHERE knowledge_table_id IN ({ph})", tuple(tbl_ids))
            conn.execute("DELETE FROM sovereign_knowledge_tables WHERE source_revision_id = ?", (revision_id,))
            conn.execute("DELETE FROM sovereign_knowledge_sections WHERE source_revision_id = ?", (revision_id,))
            conn.execute("DELETE FROM sovereign_normalized_documents WHERE source_revision_id = ?", (revision_id,))
            conn.execute(
                "UPDATE sovereign_knowledge_source_revisions SET ingestion_state = 'cancelled' WHERE source_revision_id = ?",
                (revision_id,),
            )

    def remove_source_content(self, source_id: str) -> dict[str, Any]:
        src = self.get_source(source_id)
        if src is None:
            raise KeyError(f"Source '{source_id}' not found.")
        now = utc_now_iso()
        with self._connect() as conn:
            rev_ids = [
                r["source_revision_id"]
                for r in conn.execute(
                    "SELECT source_revision_id FROM sovereign_knowledge_source_revisions WHERE source_id = ?",
                    (source_id,),
                ).fetchall()
            ]
            if rev_ids:
                ph = ",".join("?" for _ in rev_ids)
                tbl_ids = [
                    r["knowledge_table_id"]
                    for r in conn.execute(
                        f"SELECT knowledge_table_id FROM sovereign_knowledge_tables WHERE source_revision_id IN ({ph})",
                        tuple(rev_ids),
                    ).fetchall()
                ]
                if tbl_ids:
                    tph = ",".join("?" for _ in tbl_ids)
                    conn.execute(f"DELETE FROM sovereign_knowledge_table_rows WHERE knowledge_table_id IN ({tph})", tuple(tbl_ids))
                conn.execute(f"DELETE FROM sovereign_knowledge_tables WHERE source_revision_id IN ({ph})", tuple(rev_ids))
                conn.execute(f"DELETE FROM sovereign_knowledge_sections WHERE source_revision_id IN ({ph})", tuple(rev_ids))
                conn.execute(f"DELETE FROM sovereign_normalized_documents WHERE source_revision_id IN ({ph})", tuple(rev_ids))
                conn.execute(f"UPDATE sovereign_knowledge_source_revisions SET index_stale = 1 WHERE source_revision_id IN ({ph})", tuple(rev_ids))
            conn.execute(
                "UPDATE sovereign_knowledge_sources SET status = 'removed', updated_at = ? WHERE source_id = ?",
                (now, source_id),
            )
        self.refresh_collection_counts(src["knowledge_collection_id"])
        return self.get_source(source_id)  # type: ignore[return-value]

    def list_sections(self, revision_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_knowledge_sections WHERE source_revision_id = ? ORDER BY section_index ASC",
                (revision_id,),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["source_locator"] = json.loads(d.pop("source_locator_json", "{}") or "{}")
                out.append(d)
            return out

    def list_tables(self, revision_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_knowledge_tables WHERE source_revision_id = ? ORDER BY table_index ASC",
                (revision_id,),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["column_headers"] = json.loads(d.pop("column_headers_json", "[]") or "[]")
                d["preview_rows"] = json.loads(d.pop("preview_rows_json", "[]") or "[]")
                d["source_locator"] = json.loads(d.pop("source_locator_json", "{}") or "{}")
                out.append(d)
            return out

    def list_collection_sections(self, collection_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT sec.* FROM sovereign_knowledge_sections sec JOIN sovereign_knowledge_sources s ON sec.source_revision_id = s.active_revision_id WHERE sec.knowledge_collection_id = ? AND s.status = 'ingested'",
                (collection_id,),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["source_locator"] = json.loads(d.pop("source_locator_json", "{}") or "{}")
                out.append(d)
            return out

    def list_collection_tables(self, collection_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT tbl.* FROM sovereign_knowledge_tables tbl JOIN sovereign_knowledge_sources s ON tbl.source_revision_id = s.active_revision_id WHERE tbl.knowledge_collection_id = ? AND s.status = 'ingested'",
                (collection_id,),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["column_headers"] = json.loads(d.pop("column_headers_json", "[]") or "[]")
                d["preview_rows"] = json.loads(d.pop("preview_rows_json", "[]") or "[]")
                d["source_locator"] = json.loads(d.pop("source_locator_json", "{}") or "{}")
                out.append(d)
            return out

    # ── Ingestion Jobs ───────────────────────────────────────────────────────

    def create_job(self, *, collection_id: str, source_id: str, revision_id: str) -> dict[str, Any]:
        jid = f"kjob_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_ingestion_jobs (
                    job_id, knowledge_collection_id, source_id, source_revision_id,
                    state, current_stage, sections_extracted, tables_extracted,
                    warnings_json, cancel_requested, created_at, updated_at
                ) VALUES (?, ?, ?, ?, 'created', 'created', 0, 0, '[]', 0, ?, ?)
                """,
                (jid, collection_id, source_id, revision_id, now, now),
            )
            conn.execute(
                "INSERT INTO sovereign_ingestion_job_events (event_id, job_id, state, stage, message, created_at) VALUES (?, ?, 'created', 'created', 'Job created', ?)",
                (f"kevt_{uuid.uuid4().hex[:16]}", jid, now),
            )
        return self.get_job(jid)  # type: ignore[return-value]

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM sovereign_ingestion_jobs WHERE job_id = ?", (job_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["warnings"] = json.loads(d.pop("warnings_json", "[]") or "[]")
            d["cancel_requested"] = bool(d["cancel_requested"])
            return d

    def list_jobs(self, *, collection_id: str | None = None, state: str | None = None) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if collection_id:
            clauses.append("knowledge_collection_id = ?")
            params.append(collection_id)
        if state:
            clauses.append("state = ?")
            params.append(state)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connect() as conn:
            rows = conn.execute(f"SELECT * FROM sovereign_ingestion_jobs {where} ORDER BY created_at DESC", tuple(params)).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["warnings"] = json.loads(d.pop("warnings_json", "[]") or "[]")
                d["cancel_requested"] = bool(d["cancel_requested"])
                out.append(d)
            return out

    def update_job(self, job_id: str, **fields: Any) -> dict[str, Any]:
        cur = self.get_job(job_id)
        if cur is None:
            raise KeyError(f"Ingestion job '{job_id}' not found.")
        now = utc_now_iso()
        new_state = fields.get("state", cur["state"])
        new_stage = fields.get("current_stage", new_state)
        completed_at = now if new_state in {"completed", "cancelled", "failed", "interrupted"} else cur["completed_at"]
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_ingestion_jobs
                SET state = ?, current_stage = ?, sections_extracted = ?, tables_extracted = ?,
                    warnings_json = ?, error_message = ?, cancel_requested = ?,
                    updated_at = ?, completed_at = ?
                WHERE job_id = ?
                """,
                (
                    new_state, new_stage,
                    fields.get("sections_extracted", cur["sections_extracted"]),
                    fields.get("tables_extracted", cur["tables_extracted"]),
                    json.dumps(fields.get("warnings", cur["warnings"])),
                    fields.get("error_message", cur["error_message"]),
                    1 if fields.get("cancel_requested", cur["cancel_requested"]) else 0,
                    now, completed_at, job_id,
                ),
            )
            conn.execute(
                "INSERT INTO sovereign_ingestion_job_events (event_id, job_id, state, stage, message, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (f"kevt_{uuid.uuid4().hex[:16]}", job_id, new_state, new_stage, fields.get("event_message", ""), now),
            )
        return self.get_job(job_id)  # type: ignore[return-value]

    def mark_job_interrupted(self, job_id: str, message: str) -> dict[str, Any]:
        job = self.get_job(job_id)
        if job:
            self.cleanup_incomplete_revision(job["source_revision_id"])
        return self.update_job(job_id, state="interrupted", current_stage="interrupted", error_message=message, event_message=message)

    def record_export(self, *, collection_id: str, export_format: str, source_count: int, section_count: int, table_count: int, content_digest: str) -> dict[str, Any]:
        eid = f"kexp_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_knowledge_exports (
                    export_id, knowledge_collection_id, export_format, source_count,
                    section_count, table_count, content_digest, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (eid, collection_id, export_format, source_count, section_count, table_count, content_digest, now),
            )
            row = conn.execute("SELECT * FROM sovereign_knowledge_exports WHERE export_id = ?", (eid,)).fetchone()
            return dict(row)
