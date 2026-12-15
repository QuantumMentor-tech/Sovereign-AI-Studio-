"""
Strictly session-scoped SQLite repository for Step 58: Conversation and Session Memory.
Every item, candidate, summary, compaction, and conflict query is scoped to session_id.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.database.connection import open_connection
from sovereign_backend.memory.models import DEFAULT_MEMORY_MODE, utc_now_iso


class SessionMemoryRepository:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with open_connection(self.db_path) as conn:
            yield conn

    # ── Settings ─────────────────────────────────────────────────────────────

    def get_settings(self, session_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_session_memory_settings WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            return self._row_to_settings(r) if r else None

    def upsert_settings(self, s: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_session_memory_settings (
                    session_id, project_id, workspace_id, memory_mode, compaction_policy,
                    external_extraction, retention_days, archived, revision, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    memory_mode = excluded.memory_mode,
                    compaction_policy = excluded.compaction_policy,
                    external_extraction = excluded.external_extraction,
                    retention_days = excluded.retention_days,
                    archived = excluded.archived,
                    revision = sovereign_session_memory_settings.revision + 1,
                    updated_at = excluded.updated_at
                """,
                (
                    s["session_id"], s["project_id"], s.get("workspace_id"),
                    s.get("memory_mode", DEFAULT_MEMORY_MODE),
                    s.get("compaction_policy", "manual"),
                    1 if s.get("external_extraction") else 0,
                    int(s.get("retention_days", 30)),
                    1 if s.get("archived") else 0,
                    s.get("revision", 1),
                    s["updated_at"],
                ),
            )
            conn.commit()
        res = self.get_settings(s["session_id"])
        assert res is not None
        return res

    # ── Candidates ───────────────────────────────────────────────────────────

    def create_candidate(self, cand: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_session_memory_candidates (
                    candidate_id, project_id, workspace_id, session_id, memory_type,
                    title, safe_summary, structured_value_json, source_message_ids_json,
                    confidence, verification_state, sensitivity_category, status,
                    revision, created_at, updated_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cand["candidate_id"], cand["project_id"], cand.get("workspace_id"),
                    cand["session_id"], cand["memory_type"], cand["title"],
                    cand["safe_summary"], json.dumps(cand.get("structured_value", {})),
                    json.dumps(cand.get("source_message_ids", [])),
                    cand["confidence"], cand["verification_state"],
                    cand["sensitivity_category"], cand["status"], cand["revision"],
                    cand["created_at"], cand["updated_at"], cand.get("expires_at"),
                ),
            )
            conn.commit()

    def get_candidate(self, session_id: str, candidate_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_session_memory_candidates WHERE session_id = ? AND candidate_id = ?",
                (session_id, candidate_id),
            ).fetchone()
            return self._row_to_cand(r) if r else None

    def list_candidates(self, session_id: str, *, status: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if status:
                rows = conn.execute(
                    "SELECT * FROM sovereign_session_memory_candidates WHERE session_id = ? AND status = ? ORDER BY created_at DESC LIMIT 200",
                    (session_id, status),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_session_memory_candidates WHERE session_id = ? ORDER BY created_at DESC LIMIT 200",
                    (session_id,),
                ).fetchall()
            return [self._row_to_cand(r) for r in rows]

    def update_candidate_state(
        self, session_id: str, candidate_id: str, *, status: str, expected_revision: int, updated_at: str
    ) -> dict[str, Any]:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_session_memory_candidates
                SET status = ?, revision = revision + 1, updated_at = ?
                WHERE session_id = ? AND candidate_id = ? AND revision = ?
                """,
                (status, updated_at, session_id, candidate_id, expected_revision),
            )
            if (cur.rowcount or 0) == 0:
                raise ValueError("Candidate revision conflict or not found in this session.")
            conn.commit()
        res = self.get_candidate(session_id, candidate_id)
        assert res is not None
        return res

    # ── Approved Memory Items ────────────────────────────────────────────────

    def create_item(self, item: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_session_memory_items (
                    memory_item_id, project_id, workspace_id, session_id, memory_type,
                    title, safe_summary, structured_value_json, source_message_ids_json,
                    source_execution_ids_json, source_artifact_ids_json, confidence,
                    verification_state, sensitivity_category, status, revision,
                    created_at, updated_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["memory_item_id"], item["project_id"], item.get("workspace_id"),
                    item["session_id"], item["memory_type"], item["title"],
                    item["safe_summary"], json.dumps(item.get("structured_value", {})),
                    json.dumps(item.get("source_message_ids", [])),
                    json.dumps(item.get("source_execution_ids", [])),
                    json.dumps(item.get("source_artifact_ids", [])),
                    item["confidence"], item["verification_state"], item["sensitivity_category"],
                    item["status"], item["revision"], item["created_at"], item["updated_at"],
                    item.get("expires_at"),
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_session_memory_item_revisions (
                    revision_id, memory_item_id, revision, title, safe_summary,
                    structured_value_json, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"mrev_{uuid.uuid4().hex[:12]}", item["memory_item_id"],
                    item["revision"], item["title"], item["safe_summary"],
                    json.dumps(item.get("structured_value", {})), item["status"], item["created_at"],
                ),
            )
            conn.commit()

    def get_item(self, session_id: str, memory_item_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_session_memory_items WHERE session_id = ? AND memory_item_id = ?",
                (session_id, memory_item_id),
            ).fetchone()
            return self._row_to_item(r) if r else None

    def list_items(self, session_id: str, *, status: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if status:
                rows = conn.execute(
                    "SELECT * FROM sovereign_session_memory_items WHERE session_id = ? AND status = ? ORDER BY created_at DESC LIMIT 200",
                    (session_id, status),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_session_memory_items WHERE session_id = ? ORDER BY created_at DESC LIMIT 200",
                    (session_id,),
                ).fetchall()
            return [self._row_to_item(r) for r in rows]

    def update_item(
        self,
        session_id: str,
        memory_item_id: str,
        *,
        expected_revision: int,
        title: str | None = None,
        safe_summary: str | None = None,
        status: str | None = None,
        verification_state: str | None = None,
        updated_at: str,
    ) -> dict[str, Any]:
        existing = self.get_item(session_id, memory_item_id)
        if existing is None:
            raise LookupError("Memory item not found in this session.")
        new_title = title if title is not None else existing["title"]
        new_summary = safe_summary if safe_summary is not None else existing["safe_summary"]
        new_status = status if status is not None else existing["status"]
        new_ver = verification_state if verification_state is not None else existing["verification_state"]

        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_session_memory_items
                SET title = ?, safe_summary = ?, status = ?, verification_state = ?,
                    revision = revision + 1, updated_at = ?
                WHERE session_id = ? AND memory_item_id = ? AND revision = ?
                """,
                (new_title, new_summary, new_status, new_ver, updated_at, session_id, memory_item_id, expected_revision),
            )
            if (cur.rowcount or 0) == 0:
                raise ValueError("Memory item revision conflict.")
            conn.execute(
                """
                INSERT INTO sovereign_session_memory_item_revisions (
                    revision_id, memory_item_id, revision, title, safe_summary,
                    structured_value_json, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"mrev_{uuid.uuid4().hex[:12]}", memory_item_id,
                    expected_revision + 1, new_title, new_summary,
                    json.dumps(existing["structured_value"]), new_status, updated_at,
                ),
            )
            conn.commit()
        res = self.get_item(session_id, memory_item_id)
        assert res is not None
        return res

    # ── Summaries & Compactions ──────────────────────────────────────────────

    def create_summary(self, sm: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                "UPDATE sovereign_session_summaries SET superseded = 1 WHERE session_id = ? AND superseded = 0",
                (sm["session_id"],),
            )
            conn.execute(
                """
                INSERT INTO sovereign_session_summaries (
                    summary_id, session_id, covered_message_start, covered_message_end,
                    summary_text, key_decisions_json, key_constraints_json,
                    unresolved_questions_json, active_action_items_json,
                    source_message_ids_json, summarizer_kind, summary_revision,
                    superseded, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                """,
                (
                    sm["summary_id"], sm["session_id"], sm["covered_message_start"],
                    sm["covered_message_end"], sm["summary_text"],
                    json.dumps(sm["key_decisions"]), json.dumps(sm["key_constraints"]),
                    json.dumps(sm["unresolved_questions"]), json.dumps(sm["active_action_items"]),
                    json.dumps(sm["source_message_ids"]), sm["summarizer_kind"],
                    sm["summary_revision"], sm["created_at"],
                ),
            )
            conn.commit()
        return sm

    def list_summaries(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_session_summaries WHERE session_id = ? ORDER BY summary_revision DESC",
                (session_id,),
            ).fetchall()
            return [self._row_to_summary(r) for r in rows]

    def create_compaction(self, cmp: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_session_compactions (
                    compaction_id, session_id, summary_id, covered_message_start,
                    covered_message_end, preserved_recent_count, compaction_policy,
                    original_messages_kept, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)
                """,
                (
                    cmp["compaction_id"], cmp["session_id"], cmp["summary_id"],
                    cmp["covered_message_start"], cmp["covered_message_end"],
                    cmp["preserved_recent_count"], cmp["compaction_policy"], cmp["created_at"],
                ),
            )
            conn.commit()

    # ── Conflicts & Exports ──────────────────────────────────────────────────

    def create_conflict(self, cf: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_session_memory_conflicts (
                    conflict_id, session_id, memory_item_ids_json, conflict_type,
                    safe_summary, resolution_state, winning_item_id, created_at, resolved_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cf["conflict_id"], cf["session_id"], json.dumps(cf["memory_item_ids"]),
                    cf["conflict_type"], cf["safe_summary"], cf["resolution_state"],
                    cf.get("winning_item_id"), cf["created_at"], cf.get("resolved_at"),
                ),
            )
            conn.commit()

    def list_conflicts(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_session_memory_conflicts WHERE session_id = ? ORDER BY created_at DESC",
                (session_id,),
            ).fetchall()
            return [
                {
                    "conflict_id": r["conflict_id"],
                    "session_id": r["session_id"],
                    "memory_item_ids": json.loads(r["memory_item_ids_json"]),
                    "conflict_type": r["conflict_type"],
                    "safe_summary": r["safe_summary"],
                    "resolution_state": r["resolution_state"],
                    "winning_item_id": r["winning_item_id"],
                    "created_at": r["created_at"],
                    "resolved_at": r["resolved_at"],
                }
                for r in rows
            ]

    def resolve_conflict(
        self, session_id: str, conflict_id: str, *, resolution_state: str, winning_item_id: str | None, resolved_at: str
    ) -> dict[str, Any]:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_session_memory_conflicts
                SET resolution_state = ?, winning_item_id = ?, resolved_at = ?
                WHERE session_id = ? AND conflict_id = ?
                """,
                (resolution_state, winning_item_id, resolved_at, session_id, conflict_id),
            )
            if (cur.rowcount or 0) == 0:
                raise LookupError("Conflict not found in this session.")
            conn.commit()
        for c in self.list_conflicts(session_id):
            if c["conflict_id"] == conflict_id:
                return c
        raise LookupError("Conflict not found.")

    def record_export(self, exp: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_session_memory_exports (
                    export_id, session_id, export_format, item_count, summary_count,
                    content_digest, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    exp["export_id"], exp["session_id"], exp["export_format"],
                    exp["item_count"], exp["summary_count"], exp["content_digest"], exp["created_at"],
                ),
            )
            conn.commit()

    # ── Row Mappers ──────────────────────────────────────────────────────────

    @staticmethod
    def _row_to_settings(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "session_id": r["session_id"],
            "project_id": r["project_id"],
            "workspace_id": r["workspace_id"],
            "memory_mode": r["memory_mode"],
            "compaction_policy": r["compaction_policy"],
            "external_extraction": bool(r["external_extraction"]),
            "retention_days": r["retention_days"],
            "archived": bool(r["archived"]),
            "revision": r["revision"],
            "updated_at": r["updated_at"],
        }

    @staticmethod
    def _row_to_cand(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "candidate_id": r["candidate_id"],
            "project_id": r["project_id"],
            "workspace_id": r["workspace_id"],
            "session_id": r["session_id"],
            "memory_type": r["memory_type"],
            "title": r["title"],
            "safe_summary": r["safe_summary"],
            "structured_value": json.loads(r["structured_value_json"]),
            "source_message_ids": json.loads(r["source_message_ids_json"]),
            "confidence": r["confidence"],
            "verification_state": r["verification_state"],
            "sensitivity_category": r["sensitivity_category"],
            "status": r["status"],
            "revision": r["revision"],
            "created_at": r["created_at"],
            "updated_at": r["updated_at"],
            "expires_at": r["expires_at"],
        }

    @staticmethod
    def _row_to_item(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "memory_item_id": r["memory_item_id"],
            "project_id": r["project_id"],
            "workspace_id": r["workspace_id"],
            "session_id": r["session_id"],
            "memory_type": r["memory_type"],
            "title": r["title"],
            "safe_summary": r["safe_summary"],
            "structured_value": json.loads(r["structured_value_json"]),
            "source_message_ids": json.loads(r["source_message_ids_json"]),
            "source_execution_ids": json.loads(r["source_execution_ids_json"]),
            "source_artifact_ids": json.loads(r["source_artifact_ids_json"]),
            "confidence": r["confidence"],
            "verification_state": r["verification_state"],
            "sensitivity_category": r["sensitivity_category"],
            "status": r["status"],
            "revision": r["revision"],
            "created_at": r["created_at"],
            "updated_at": r["updated_at"],
            "expires_at": r["expires_at"],
        }

    @staticmethod
    def _row_to_summary(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "summary_id": r["summary_id"],
            "session_id": r["session_id"],
            "covered_message_start": r["covered_message_start"],
            "covered_message_end": r["covered_message_end"],
            "summary_text": r["summary_text"],
            "key_decisions": json.loads(r["key_decisions_json"]),
            "key_constraints": json.loads(r["key_constraints_json"]),
            "unresolved_questions": json.loads(r["unresolved_questions_json"]),
            "active_action_items": json.loads(r["active_action_items_json"]),
            "source_message_ids": json.loads(r["source_message_ids_json"]),
            "summarizer_kind": r["summarizer_kind"],
            "summary_revision": r["summary_revision"],
            "superseded": bool(r["superseded"]),
            "created_at": r["created_at"],
        }
