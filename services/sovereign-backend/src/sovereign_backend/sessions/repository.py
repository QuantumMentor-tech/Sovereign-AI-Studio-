"""
Generation sessions, messages, and generation-runs SQLite repository — Step 35.
Uses Step 25 transaction helpers. Never logs prompt or response content.
"""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.sessions.models import (
    GenerationSessionResponse,
    SESSION_LIMITS,
    SessionGenerationRunResponse,
    SessionMessageResponse,
)

__all__ = ["GenerationSessionRepository"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_session(row) -> GenerationSessionResponse:
    return GenerationSessionResponse(
        session_id=row["session_id"],
        project_id=row["project_id"],
        workspace_id=row["workspace_id"],
        model_id=row["model_id"],
        model_profile_id=row["model_profile_id"],
        title=row["title"],
        system_instruction=row["system_instruction"],
        prompt_template_id=row["prompt_template_id"],
        generation_preset_id=row["generation_preset_id"],
        context_strategy=row["context_strategy"],
        status=row["status"],
        revision=row["revision"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        archived_at=row["archived_at"],
        last_message_at=row["last_message_at"],
    )


def _row_to_message(row) -> SessionMessageResponse:
    return SessionMessageResponse(
        message_id=row["message_id"],
        session_id=row["session_id"],
        role=row["role"],
        content=row["content"],
        sequence_number=int(row["sequence_number"]),
        status=row["status"],
        generation_run_id=row["generation_run_id"],
        token_estimate=int(row["token_estimate"]),
        token_estimate_confidence=row["token_estimate_confidence"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def _row_to_run(row) -> SessionGenerationRunResponse:
    return SessionGenerationRunResponse(
        generation_run_id=row["generation_run_id"],
        session_id=row["session_id"],
        user_message_id=row["user_message_id"],
        assistant_message_id=row["assistant_message_id"],
        model_id=row["model_id"],
        model_profile_id=row["model_profile_id"],
        generation_preset_id=row["generation_preset_id"],
        status=row["status"],
        finish_reason=row["finish_reason"],
        estimated_input_tokens=row["estimated_input_tokens"],
        generated_token_count=row["generated_token_count"],
        duration_ms=row["duration_ms"],
        failure_code=row["failure_code"],
        created_at=row["created_at"],
        completed_at=row["completed_at"],
    )


class GenerationSessionRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def list_sessions(
        self,
        *,
        project_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
        model_id: Optional[str] = None,
        search: Optional[str] = None,
        include_archived: bool = False,
        limit: int = 100,
    ) -> list[GenerationSessionResponse]:
        clauses: list[str] = []
        params: list[object] = []
        if project_id:
            clauses.append("project_id = ?")
            params.append(project_id)
        if workspace_id:
            clauses.append("workspace_id = ?")
            params.append(workspace_id)
        if model_id:
            clauses.append("model_id = ?")
            params.append(model_id)
        if not include_archived:
            clauses.append("status = 'active'")
        if search and search.strip():
            clauses.append("LOWER(title) LIKE ?")
            params.append(f"%{search.strip().lower()}%")
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        bounded = max(1, min(limit, SESSION_LIMITS["max_sessions_per_list"]))
        params.append(bounded)
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(
                f"SELECT * FROM sovereign_generation_sessions {where} "
                "ORDER BY COALESCE(last_message_at, updated_at) DESC LIMIT ?",
                params,
            ).fetchall()
        return [_row_to_session(r) for r in rows]

    def get_session(self, session_id: str) -> Optional[GenerationSessionResponse]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_generation_sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        return _row_to_session(row) if row else None

    def create_session(
        self,
        *,
        project_id: str,
        workspace_id: Optional[str],
        model_id: str,
        model_profile_id: str,
        title: str,
        system_instruction: Optional[str],
        prompt_template_id: Optional[str],
        generation_preset_id: Optional[str],
        context_strategy: str,
    ) -> GenerationSessionResponse:
        session_id = str(uuid.uuid4())
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                """
                INSERT INTO sovereign_generation_sessions (
                    session_id, project_id, workspace_id, model_id, model_profile_id,
                    title, system_instruction, prompt_template_id, generation_preset_id,
                    context_strategy, status, revision, created_at, updated_at,
                    archived_at, last_message_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', 1, ?, ?, NULL, NULL)
                """,
                (
                    session_id, project_id, workspace_id, model_id, model_profile_id,
                    title, system_instruction, prompt_template_id, generation_preset_id,
                    context_strategy, now, now,
                ),
            )
        created = self.get_session(session_id)
        assert created is not None
        return created

    def update_session(
        self,
        session_id: str,
        expected_revision: int,
        updates: dict,
    ) -> Optional[GenerationSessionResponse]:
        now = _now()
        clean: dict[str, object] = {}
        direct_fields = (
            "workspace_id", "model_id", "model_profile_id", "title",
            "system_instruction", "prompt_template_id", "generation_preset_id",
            "context_strategy",
        )
        for field in direct_fields:
            if field in updates:
                clean[field] = updates[field]
        if updates.get("clear_workspace"):
            clean["workspace_id"] = None
        if updates.get("clear_system_instruction"):
            clean["system_instruction"] = None
        if updates.get("clear_prompt_template"):
            clean["prompt_template_id"] = None
        if updates.get("clear_generation_preset"):
            clean["generation_preset_id"] = None

        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision, status FROM sovereign_generation_sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            if row is None:
                return None
            if row["revision"] != expected_revision:
                raise ValueError(
                    f"Revision conflict: expected {expected_revision}, got {row['revision']}"
                )
            if row["status"] == "archived":
                raise ValueError("Cannot edit an archived session")
            if clean:
                set_clauses = ", ".join(f"{k} = ?" for k in clean)
                vals = list(clean.values()) + [now, session_id, expected_revision]
                cur = conn.execute(
                    f"UPDATE sovereign_generation_sessions "
                    f"SET {set_clauses}, revision = revision + 1, updated_at = ? "
                    f"WHERE session_id = ? AND revision = ?",
                    vals,
                )
            else:
                cur = conn.execute(
                    "UPDATE sovereign_generation_sessions "
                    "SET revision = revision + 1, updated_at = ? "
                    "WHERE session_id = ? AND revision = ?",
                    (now, session_id, expected_revision),
                )
            if cur.rowcount == 0:
                raise ValueError("Revision conflict")
        return self.get_session(session_id)

    def set_status(
        self,
        session_id: str,
        expected_revision: int,
        target_status: str,
    ) -> Optional[GenerationSessionResponse]:
        now = _now()
        archived_at = now if target_status == "archived" else None
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision FROM sovereign_generation_sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            if row is None:
                return None
            if row["revision"] != expected_revision:
                raise ValueError(
                    f"Revision conflict: expected {expected_revision}, got {row['revision']}"
                )
            cur = conn.execute(
                """
                UPDATE sovereign_generation_sessions
                SET status = ?, archived_at = ?, revision = revision + 1, updated_at = ?
                WHERE session_id = ? AND revision = ?
                """,
                (target_status, archived_at, now, session_id, expected_revision),
            )
            if cur.rowcount == 0:
                raise ValueError("Revision conflict")
        return self.get_session(session_id)

    def list_messages(
        self,
        session_id: str,
        *,
        limit: int = 500,
    ) -> list[SessionMessageResponse]:
        bounded = max(1, min(limit, SESSION_LIMITS["max_persisted_messages"]))
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_session_messages "
                "WHERE session_id = ? ORDER BY sequence_number ASC LIMIT ?",
                (session_id, bounded),
            ).fetchall()
        return [_row_to_message(r) for r in rows]

    def get_session_storage_stats(self, session_id: str) -> tuple[int, int]:
        """Return (message_count, total_content_utf8_bytes) for a session."""
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS cnt, COALESCE(SUM(LENGTH(CAST(content AS BLOB))), 0) AS total_bytes "
                "FROM sovereign_session_messages WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        return int(row["cnt"]), int(row["total_bytes"])

    def has_running_generation(self, session_id: str) -> bool:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT 1 FROM sovereign_session_generation_runs "
                "WHERE session_id = ? AND status = 'running' LIMIT 1",
                (session_id,),
            ).fetchone()
        return row is not None

    def append_user_message_and_start_run(
        self,
        *,
        session_id: str,
        content: str,
        token_estimate: int,
        token_estimate_confidence: str,
        model_id: str,
        model_profile_id: str,
        generation_preset_id: Optional[str],
    ) -> tuple[SessionMessageResponse, SessionGenerationRunResponse]:
        """Atomically persist user message + 'running' generation run."""
        msg_id = str(uuid.uuid4())
        run_id = str(uuid.uuid4())
        now = _now()
        content_bytes = len(content.encode("utf-8"))

        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            sess = conn.execute(
                "SELECT status FROM sovereign_generation_sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            if sess is None:
                raise ValueError(f"Session not found: {session_id}")
            if sess["status"] != "active":
                raise ValueError("Cannot generate in an archived session")

            active_run = conn.execute(
                "SELECT 1 FROM sovereign_session_generation_runs "
                "WHERE session_id = ? AND status = 'running' LIMIT 1",
                (session_id,),
            ).fetchone()
            if active_run is not None:
                raise ValueError("A generation is already active for this session")

            stats = conn.execute(
                "SELECT COUNT(*) AS cnt, COALESCE(SUM(LENGTH(CAST(content AS BLOB))), 0) AS total_bytes, "
                "COALESCE(MAX(sequence_number), 0) AS max_seq "
                "FROM sovereign_session_messages WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            cnt = int(stats["cnt"])
            total_bytes = int(stats["total_bytes"])
            next_seq = int(stats["max_seq"]) + 1

            # Reserve room for user + assistant pair (or at least 1 message)
            if cnt >= SESSION_LIMITS["max_persisted_messages"]:
                raise ValueError(
                    f"Session message limit ({SESSION_LIMITS['max_persisted_messages']}) reached. "
                    "Archive this session or start a new one."
                )
            if total_bytes + content_bytes > SESSION_LIMITS["max_persisted_content_bytes"]:
                raise ValueError(
                    "Session content size limit (4 MiB) reached. Archive this session or start a new one."
                )

            conn.execute(
                """
                INSERT INTO sovereign_session_messages (
                    message_id, session_id, role, content, sequence_number,
                    status, generation_run_id, token_estimate, token_estimate_confidence,
                    created_at, updated_at
                ) VALUES (?, ?, 'user', ?, ?, 'committed', ?, ?, ?, ?, ?)
                """,
                (
                    msg_id, session_id, content, next_seq,
                    run_id, token_estimate, token_estimate_confidence, now, now,
                ),
            )

            conn.execute(
                """
                INSERT INTO sovereign_session_generation_runs (
                    generation_run_id, session_id, user_message_id, assistant_message_id,
                    model_id, model_profile_id, generation_preset_id, status,
                    finish_reason, estimated_input_tokens, generated_token_count,
                    duration_ms, failure_code, created_at, completed_at
                ) VALUES (?, ?, ?, NULL, ?, ?, ?, 'running', NULL, NULL, NULL, NULL, NULL, ?, NULL)
                """,
                (
                    run_id, session_id, msg_id, model_id, model_profile_id,
                    generation_preset_id, now,
                ),
            )

            conn.execute(
                "UPDATE sovereign_generation_sessions "
                "SET last_message_at = ?, updated_at = ?, revision = revision + 1 "
                "WHERE session_id = ?",
                (now, now, session_id),
            )

            msg_row = conn.execute(
                "SELECT * FROM sovereign_session_messages WHERE message_id = ?",
                (msg_id,),
            ).fetchone()
            run_row = conn.execute(
                "SELECT * FROM sovereign_session_generation_runs WHERE generation_run_id = ?",
                (run_id,),
            ).fetchone()
        return _row_to_message(msg_row), _row_to_run(run_row)

    def complete_generation_success(
        self,
        *,
        session_id: str,
        generation_run_id: str,
        assistant_content: str,
        token_estimate: int,
        token_estimate_confidence: str,
        finish_reason: str,
        estimated_input_tokens: int,
        generated_token_count: Optional[int],
        duration_ms: Optional[int],
    ) -> tuple[SessionMessageResponse, SessionGenerationRunResponse, GenerationSessionResponse]:
        """Atomically save completed assistant message, update run, and bump session."""
        assistant_msg_id = str(uuid.uuid4())
        now = _now()
        content_bytes = len(assistant_content.encode("utf-8"))

        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            stats = conn.execute(
                "SELECT COUNT(*) AS cnt, COALESCE(SUM(LENGTH(CAST(content AS BLOB))), 0) AS total_bytes, "
                "COALESCE(MAX(sequence_number), 0) AS max_seq "
                "FROM sovereign_session_messages WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            if int(stats["cnt"]) >= SESSION_LIMITS["max_persisted_messages"]:
                raise ValueError("Session message limit reached before saving assistant response")
            if int(stats["total_bytes"]) + content_bytes > SESSION_LIMITS["max_persisted_content_bytes"]:
                raise ValueError("Session content size limit reached before saving assistant response")
            next_seq = int(stats["max_seq"]) + 1

            conn.execute(
                """
                INSERT INTO sovereign_session_messages (
                    message_id, session_id, role, content, sequence_number,
                    status, generation_run_id, token_estimate, token_estimate_confidence,
                    created_at, updated_at
                ) VALUES (?, ?, 'assistant', ?, ?, 'committed', ?, ?, ?, ?, ?)
                """,
                (
                    assistant_msg_id, session_id, assistant_content, next_seq,
                    generation_run_id, token_estimate, token_estimate_confidence, now, now,
                ),
            )

            conn.execute(
                """
                UPDATE sovereign_session_generation_runs
                SET assistant_message_id = ?, status = 'succeeded', finish_reason = ?,
                    estimated_input_tokens = ?, generated_token_count = ?,
                    duration_ms = ?, completed_at = ?
                WHERE generation_run_id = ?
                """,
                (
                    assistant_msg_id, finish_reason, estimated_input_tokens,
                    generated_token_count, duration_ms, now, generation_run_id,
                ),
            )

            conn.execute(
                "UPDATE sovereign_generation_sessions "
                "SET last_message_at = ?, updated_at = ?, revision = revision + 1 "
                "WHERE session_id = ?",
                (now, now, session_id),
            )

            msg_row = conn.execute(
                "SELECT * FROM sovereign_session_messages WHERE message_id = ?",
                (assistant_msg_id,),
            ).fetchone()
            run_row = conn.execute(
                "SELECT * FROM sovereign_session_generation_runs WHERE generation_run_id = ?",
                (generation_run_id,),
            ).fetchone()
            sess_row = conn.execute(
                "SELECT * FROM sovereign_generation_sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()

        return _row_to_message(msg_row), _row_to_run(run_row), _row_to_session(sess_row)

    def complete_generation_failure(
        self,
        *,
        generation_run_id: str,
        status: str,
        failure_code: str,
        estimated_input_tokens: Optional[int] = None,
        duration_ms: Optional[int] = None,
    ) -> Optional[SessionGenerationRunResponse]:
        """Record safe generation failure without creating a fake or partial assistant message."""
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                """
                UPDATE sovereign_session_generation_runs
                SET status = ?, failure_code = ?, estimated_input_tokens = ?,
                    duration_ms = ?, completed_at = ?
                WHERE generation_run_id = ?
                """,
                (status, failure_code, estimated_input_tokens, duration_ms, now, generation_run_id),
            )
            row = conn.execute(
                "SELECT * FROM sovereign_session_generation_runs WHERE generation_run_id = ?",
                (generation_run_id,),
            ).fetchone()
        return _row_to_run(row) if row else None
