"""
SQLite persistence for Step 55 browser sessions, requests, and redirects.
"""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from sovereign_backend.browser_tools.models import BrowserRequestRecord, BrowserSessionRecord
from sovereign_backend.database.connection import open_connection


class BrowserToolsRepository:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with open_connection(self.db_path) as conn:
            yield conn

    def create_session(self, sess: BrowserSessionRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_browser_sessions (
                    browser_session_id, mode, trace_id, execution_run_id, authorization_grant_id,
                    state, request_count, origin_count, max_pages, max_origins,
                    started_at, updated_at, completed_at, revision
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    sess.browser_session_id,
                    sess.mode,
                    sess.trace_id,
                    sess.execution_run_id,
                    sess.authorization_grant_id,
                    sess.state,
                    sess.request_count,
                    sess.origin_count,
                    sess.max_pages,
                    sess.max_origins,
                    sess.started_at,
                    sess.updated_at,
                    sess.completed_at,
                    sess.revision,
                ),
            )
            conn.commit()

    def get_session(self, session_id: str) -> BrowserSessionRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_browser_sessions WHERE browser_session_id = ?",
                (session_id,),
            ).fetchone()
            return self._row_to_session(r) if r else None

    def list_sessions(self, *, state: str | None = None, limit: int = 50) -> list[BrowserSessionRecord]:
        capped = min(max(1, limit), 200)
        with self._connect() as conn:
            if state:
                rows = conn.execute(
                    "SELECT * FROM sovereign_browser_sessions WHERE state = ? ORDER BY started_at DESC LIMIT ?",
                    (state, capped),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_browser_sessions ORDER BY started_at DESC LIMIT ?",
                    (capped,),
                ).fetchall()
            return [self._row_to_session(r) for r in rows]

    def update_session(self, sess: BrowserSessionRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_browser_sessions
                SET state = ?, request_count = ?, origin_count = ?, updated_at = ?, completed_at = ?, revision = revision + 1
                WHERE browser_session_id = ?
                """,
                (
                    sess.state,
                    sess.request_count,
                    sess.origin_count,
                    sess.updated_at,
                    sess.completed_at,
                    sess.browser_session_id,
                ),
            )
            conn.commit()

    def record_request(self, req: BrowserRequestRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_browser_requests (
                    request_id, browser_session_id, normalized_url, hostname, scheme, port,
                    method, status_code, content_type, content_length, content_digest,
                    robots_state, outcome, failure_code, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    req.request_id,
                    req.browser_session_id,
                    req.normalized_url,
                    req.hostname,
                    req.scheme,
                    req.port,
                    req.method,
                    req.status_code,
                    req.content_type,
                    req.content_length,
                    req.content_digest,
                    req.robots_state,
                    req.outcome,
                    req.failure_code,
                    req.created_at,
                ),
            )
            conn.commit()

    def record_redirect(
        self,
        *,
        redirect_id: str,
        request_id: str,
        hop_index: int,
        from_url: str,
        to_url: str,
        status_code: int,
        allowed: bool,
        reason: str | None,
        created_at: str,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_browser_redirects (
                    redirect_id, request_id, hop_index, from_url, to_url, status_code, allowed, reason, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    redirect_id,
                    request_id,
                    hop_index,
                    from_url,
                    to_url,
                    status_code,
                    1 if allowed else 0,
                    reason,
                    created_at,
                ),
            )
            conn.commit()

    def recover_active_sessions_on_startup(self, now_iso: str) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_browser_sessions
                SET state = 'failed', updated_at = ?, completed_at = ?, revision = revision + 1
                WHERE state IN ('created', 'validating', 'active', 'cancelling')
                """,
                (now_iso, now_iso),
            )
            conn.commit()
            return cur.rowcount or 0

    @staticmethod
    def _row_to_session(r: sqlite3.Row) -> BrowserSessionRecord:
        return BrowserSessionRecord(
            browser_session_id=r["browser_session_id"],
            mode=r["mode"],
            trace_id=r["trace_id"],
            execution_run_id=r["execution_run_id"],
            authorization_grant_id=r["authorization_grant_id"],
            state=r["state"],
            request_count=r["request_count"],
            origin_count=r["origin_count"],
            max_pages=r["max_pages"],
            max_origins=r["max_origins"],
            started_at=r["started_at"],
            updated_at=r["updated_at"],
            completed_at=r["completed_at"],
            revision=r["revision"],
        )
