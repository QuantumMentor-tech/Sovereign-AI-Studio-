"""
SQLite repository for Step 59: User Profile and Long-Term Memory.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.database.connection import open_connection
from sovereign_backend.memory.long_term.models import (
    DEFAULT_BUDGET_RATIO,
    HARD_MAX_BUDGET_RATIO,
    LONG_TERM_MEMORY_POLICY_VERSION,
    utc_now_iso,
)


def _row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return dict(row)


class LongTermMemoryRepository:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with open_connection(self.db_path) as conn:
            yield conn
            conn.commit()

    # ── Settings & Policy ────────────────────────────────────────────────────

    def ensure_policy_version(self) -> None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT policy_version_id FROM sovereign_long_term_memory_policy_versions WHERE version = ?",
                (LONG_TERM_MEMORY_POLICY_VERSION,),
            ).fetchone()
            if row is None:
                conn.execute(
                    "INSERT INTO sovereign_long_term_memory_policy_versions (policy_version_id, version, created_at) VALUES (?, ?, ?)",
                    (str(uuid.uuid4()), LONG_TERM_MEMORY_POLICY_VERSION, utc_now_iso()),
                )

    def get_settings(self, user_profile_id: str) -> dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_long_term_memory_settings WHERE user_profile_id = ?",
                (user_profile_id,),
            ).fetchone()
            if row is None:
                now = utc_now_iso()
                conn.execute(
                    """
                    INSERT INTO sovereign_long_term_memory_settings
                        (user_profile_id, enabled, automatic_context_use, suggestion_enabled,
                         default_budget_ratio, max_budget_ratio, default_expiration, revision, updated_at)
                    VALUES (?, 1, 0, 1, ?, ?, 'never', 1, ?)
                    """,
                    (user_profile_id, DEFAULT_BUDGET_RATIO, HARD_MAX_BUDGET_RATIO, now),
                )
                conn.commit()
                row = conn.execute(
                    "SELECT * FROM sovereign_long_term_memory_settings WHERE user_profile_id = ?",
                    (user_profile_id,),
                ).fetchone()
            d = dict(row)
            d["enabled"] = bool(d["enabled"])
            d["automatic_context_use"] = bool(d["automatic_context_use"])
            d["suggestion_enabled"] = bool(d["suggestion_enabled"])
            return d

    def update_settings(self, user_profile_id: str, **updates: Any) -> dict[str, Any]:
        current = self.get_settings(user_profile_id)
        enabled = 1 if updates.get("enabled", current["enabled"]) else 0
        auto_ctx = 1 if updates.get("automatic_context_use", current["automatic_context_use"]) else 0
        sugg = 1 if updates.get("suggestion_enabled", current["suggestion_enabled"]) else 0
        budget = float(updates.get("default_budget_ratio", current["default_budget_ratio"]))
        budget = min(max(0.0, budget), HARD_MAX_BUDGET_RATIO)
        default_exp = str(updates.get("default_expiration", current["default_expiration"]))
        new_rev = int(current["revision"]) + 1
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_long_term_memory_settings
                SET enabled = ?, automatic_context_use = ?, suggestion_enabled = ?,
                    default_budget_ratio = ?, default_expiration = ?, revision = ?, updated_at = ?
                WHERE user_profile_id = ?
                """,
                (enabled, auto_ctx, sugg, budget, default_exp, new_rev, now, user_profile_id),
            )
        return self.get_settings(user_profile_id)

    # ── Items & Revisions ────────────────────────────────────────────────────

    def _hydrate_item(self, row: sqlite3.Row | None) -> dict[str, Any] | None:
        if row is None:
            return None
        d = dict(row)
        d["structured_value"] = json.loads(d.pop("structured_value_json", "{}") or "{}")
        return d

    def create_item(
        self,
        *,
        user_profile_id: str,
        category: str,
        scope: str,
        scope_target: str | None,
        title: str,
        statement: str,
        structured_value: dict[str, Any],
        source_type: str,
        confidence: str,
        verification_state: str,
        sensitivity_category: str,
        context_eligibility: str,
        priority: int,
        expiration_policy: str,
        expires_at: str | None,
        source_session_id: str | None = None,
        source_session_item_id: str | None = None,
        source_import_id: str | None = None,
        source_note: str = "",
    ) -> dict[str, Any]:
        item_id = f"ltm_{uuid.uuid4().hex[:16]}"
        rev_id = f"ltmrev_{uuid.uuid4().hex[:16]}"
        src_id = f"ltmsrc_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        sv_json = json.dumps(structured_value or {}, sort_keys=True)
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_long_term_memory_items (
                    long_term_memory_id, user_profile_id, category, scope, scope_target,
                    title, statement, structured_value_json, source_type, confidence,
                    verification_state, sensitivity_category, context_eligibility, priority,
                    status, revision, expiration_policy, created_at, updated_at, last_used_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', 1, ?, ?, ?, NULL, ?)
                """,
                (
                    item_id, user_profile_id, category, scope, scope_target,
                    title, statement, sv_json, source_type, confidence,
                    verification_state, sensitivity_category, context_eligibility, priority,
                    expiration_policy, now, now, expires_at,
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_long_term_memory_item_revisions (
                    revision_id, long_term_memory_id, revision, title, statement,
                    structured_value_json, scope, scope_target, confidence, verification_state,
                    sensitivity_category, context_eligibility, priority, status,
                    expiration_policy, expires_at, change_reason, created_at
                ) VALUES (?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', ?, ?, 'initial_creation', ?)
                """,
                (
                    rev_id, item_id, title, statement, sv_json, scope, scope_target,
                    confidence, verification_state, sensitivity_category, context_eligibility,
                    priority, expiration_policy, expires_at, now,
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_long_term_memory_sources (
                    source_id, long_term_memory_id, source_type, source_session_id,
                    source_session_item_id, source_import_id, note, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    src_id, item_id, source_type, source_session_id,
                    source_session_item_id, source_import_id, source_note, now,
                ),
            )
            conn.commit()
        return self.get_item(item_id)  # type: ignore[return-value]

    def get_item(self, long_term_memory_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_long_term_memory_items WHERE long_term_memory_id = ?",
                (long_term_memory_id,),
            ).fetchone()
            return self._hydrate_item(row)

    def list_items(
        self,
        user_profile_id: str,
        *,
        category: str | None = None,
        status: str | None = None,
        scope: str | None = None,
        search: str | None = None,
        include_deleted: bool = False,
    ) -> list[dict[str, Any]]:
        clauses = ["user_profile_id = ?"]
        params: list[Any] = [user_profile_id]
        if not include_deleted and status != "deleted":
            clauses.append("status != 'deleted'")
        if category:
            clauses.append("category = ?")
            params.append(category)
        if status:
            clauses.append("status = ?")
            params.append(status)
        if scope:
            clauses.append("scope = ?")
            params.append(scope)
        if search:
            like = f"%{search.strip()}%"
            clauses.append("(title LIKE ? OR statement LIKE ?)")
            params.extend([like, like])
        sql = f"SELECT * FROM sovereign_long_term_memory_items WHERE {' AND '.join(clauses)} ORDER BY priority DESC, updated_at DESC"
        with self._connect() as conn:
            rows = conn.execute(sql, tuple(params)).fetchall()
            return [self._hydrate_item(r) for r in rows if r is not None]  # type: ignore[misc]

    def update_item(
        self,
        long_term_memory_id: str,
        *,
        expected_revision: int | None = None,
        change_reason: str = "user_edit",
        **fields: Any,
    ) -> dict[str, Any]:
        current = self.get_item(long_term_memory_id)
        if current is None:
            raise KeyError(f"Long-term memory '{long_term_memory_id}' not found.")
        if expected_revision is not None and int(current["revision"]) != int(expected_revision):
            raise ValueError(
                f"Revision conflict: expected {expected_revision}, actual {current['revision']}."
            )
        new_rev = int(current["revision"]) + 1
        now = utc_now_iso()
        merged = {
            "title": fields.get("title", current["title"]),
            "statement": fields.get("statement", current["statement"]),
            "structured_value": fields.get("structured_value", current["structured_value"]),
            "scope": fields.get("scope", current["scope"]),
            "scope_target": fields.get("scope_target", current["scope_target"]),
            "confidence": fields.get("confidence", current["confidence"]),
            "verification_state": fields.get("verification_state", current["verification_state"]),
            "sensitivity_category": fields.get("sensitivity_category", current["sensitivity_category"]),
            "context_eligibility": fields.get("context_eligibility", current["context_eligibility"]),
            "priority": fields.get("priority", current["priority"]),
            "status": fields.get("status", current["status"]),
            "expiration_policy": fields.get("expiration_policy", current["expiration_policy"]),
            "expires_at": fields.get("expires_at", current["expires_at"]),
        }
        sv_json = json.dumps(merged["structured_value"] or {}, sort_keys=True)
        rev_id = f"ltmrev_{uuid.uuid4().hex[:16]}"
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_long_term_memory_items
                SET title = ?, statement = ?, structured_value_json = ?, scope = ?, scope_target = ?,
                    confidence = ?, verification_state = ?, sensitivity_category = ?, context_eligibility = ?,
                    priority = ?, status = ?, revision = ?, expiration_policy = ?, expires_at = ?, updated_at = ?
                WHERE long_term_memory_id = ?
                """,
                (
                    merged["title"], merged["statement"], sv_json, merged["scope"], merged["scope_target"],
                    merged["confidence"], merged["verification_state"], merged["sensitivity_category"],
                    merged["context_eligibility"], merged["priority"], merged["status"], new_rev,
                    merged["expiration_policy"], merged["expires_at"], now, long_term_memory_id,
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_long_term_memory_item_revisions (
                    revision_id, long_term_memory_id, revision, title, statement,
                    structured_value_json, scope, scope_target, confidence, verification_state,
                    sensitivity_category, context_eligibility, priority, status,
                    expiration_policy, expires_at, change_reason, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rev_id, long_term_memory_id, new_rev, merged["title"], merged["statement"],
                    sv_json, merged["scope"], merged["scope_target"], merged["confidence"],
                    merged["verification_state"], merged["sensitivity_category"],
                    merged["context_eligibility"], merged["priority"], merged["status"],
                    merged["expiration_policy"], merged["expires_at"], change_reason, now,
                ),
            )
            conn.commit()
        return self.get_item(long_term_memory_id)  # type: ignore[return-value]

    def list_revisions(self, long_term_memory_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_long_term_memory_item_revisions WHERE long_term_memory_id = ? ORDER BY revision DESC",
                (long_term_memory_id,),
            ).fetchall()
            out: list[dict[str, Any]] = []
            for r in rows:
                d = dict(r)
                d["structured_value"] = json.loads(d.pop("structured_value_json", "{}") or "{}")
                out.append(d)
            return out

    def list_sources(self, long_term_memory_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_long_term_memory_sources WHERE long_term_memory_id = ? ORDER BY created_at DESC",
                (long_term_memory_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def delete_all_for_profile(self, user_profile_id: str) -> int:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT long_term_memory_id FROM sovereign_long_term_memory_items WHERE user_profile_id = ?",
                (user_profile_id,),
            ).fetchall()
            ids = [r["long_term_memory_id"] for r in rows]
            if ids:
                placeholders = ",".join("?" for _ in ids)
                conn.execute(f"DELETE FROM sovereign_long_term_memory_item_revisions WHERE long_term_memory_id IN ({placeholders})", tuple(ids))
                conn.execute(f"DELETE FROM sovereign_long_term_memory_sources WHERE long_term_memory_id IN ({placeholders})", tuple(ids))
            conn.execute("DELETE FROM sovereign_long_term_memory_items WHERE user_profile_id = ?", (user_profile_id,))
            conn.execute("DELETE FROM sovereign_long_term_memory_promotions WHERE user_profile_id = ?", (user_profile_id,))
            conn.execute("DELETE FROM sovereign_long_term_memory_conflicts WHERE user_profile_id = ?", (user_profile_id,))
            conn.execute("DELETE FROM sovereign_long_term_memory_use_records WHERE user_profile_id = ?", (user_profile_id,))
            return len(ids)

    # ── Promotions ───────────────────────────────────────────────────────────

    def create_promotion(
        self,
        *,
        user_profile_id: str,
        source_session_id: str,
        source_session_item_id: str,
        long_term_memory_id: str | None,
        status: str,
        proposed_category: str,
        proposed_scope: str,
        proposed_scope_target: str | None,
        proposed_title: str,
        proposed_statement: str,
        sensitivity_category: str,
        rejection_reason: str | None = None,
    ) -> dict[str, Any]:
        promo_id = f"ltmpromo_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        decided = now if status in {"approved", "rejected"} else None
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_long_term_memory_promotions (
                    promotion_id, user_profile_id, source_session_id, source_session_item_id,
                    long_term_memory_id, status, proposed_category, proposed_scope,
                    proposed_scope_target, proposed_title, proposed_statement,
                    sensitivity_category, rejection_reason, created_at, decided_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    promo_id, user_profile_id, source_session_id, source_session_item_id,
                    long_term_memory_id, status, proposed_category, proposed_scope,
                    proposed_scope_target, proposed_title, proposed_statement,
                    sensitivity_category, rejection_reason, now, decided,
                ),
            )
            row = conn.execute(
                "SELECT * FROM sovereign_long_term_memory_promotions WHERE promotion_id = ?",
                (promo_id,),
            ).fetchone()
            return dict(row)

    def list_promotions(self, user_profile_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_long_term_memory_promotions WHERE user_profile_id = ? ORDER BY created_at DESC",
                (user_profile_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    # ── Conflicts ────────────────────────────────────────────────────────────

    def create_conflict(
        self,
        *,
        user_profile_id: str,
        memory_item_a_id: str,
        memory_item_b_id: str,
        conflict_type: str,
        reason: str,
    ) -> dict[str, Any]:
        conflict_id = f"ltmconf_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_long_term_memory_conflicts (
                    conflict_id, user_profile_id, memory_item_a_id, memory_item_b_id,
                    conflict_type, reason, resolution_state, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'open', ?)
                """,
                (conflict_id, user_profile_id, memory_item_a_id, memory_item_b_id, conflict_type, reason, now),
            )
            row = conn.execute(
                "SELECT * FROM sovereign_long_term_memory_conflicts WHERE conflict_id = ?",
                (conflict_id,),
            ).fetchone()
            return dict(row)

    def get_conflict(self, conflict_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_long_term_memory_conflicts WHERE conflict_id = ?",
                (conflict_id,),
            ).fetchone()
            return _row_to_dict(row)

    def list_conflicts(self, user_profile_id: str, *, resolution_state: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if resolution_state:
                rows = conn.execute(
                    "SELECT * FROM sovereign_long_term_memory_conflicts WHERE user_profile_id = ? AND resolution_state = ? ORDER BY created_at DESC",
                    (user_profile_id, resolution_state),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_long_term_memory_conflicts WHERE user_profile_id = ? ORDER BY created_at DESC",
                    (user_profile_id,),
                ).fetchall()
            return [dict(r) for r in rows]

    def resolve_conflict(
        self,
        conflict_id: str,
        *,
        resolution_state: str,
        winning_memory_id: str | None = None,
        resolution_note: str = "",
    ) -> dict[str, Any]:
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_long_term_memory_conflicts
                SET resolution_state = ?, winning_memory_id = ?, resolution_note = ?, resolved_at = ?
                WHERE conflict_id = ?
                """,
                (resolution_state, winning_memory_id, resolution_note, now, conflict_id),
            )
        updated = self.get_conflict(conflict_id)
        if updated is None:
            raise KeyError(f"Conflict '{conflict_id}' not found.")
        return updated

    # ── Use Records ──────────────────────────────────────────────────────────

    def record_use(
        self,
        *,
        user_profile_id: str,
        session_id: str,
        execution_id: str | None,
        long_term_memory_id: str,
        memory_revision: int,
        selection_reason: str,
        estimated_tokens: int,
        included: bool,
        excluded_reason: str | None = None,
    ) -> dict[str, Any]:
        rec_id = f"ltmuse_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_long_term_memory_use_records (
                    use_record_id, user_profile_id, session_id, execution_id,
                    long_term_memory_id, memory_revision, selection_reason,
                    estimated_tokens, included, excluded_reason, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec_id, user_profile_id, session_id, execution_id,
                    long_term_memory_id, memory_revision, selection_reason,
                    estimated_tokens, 1 if included else 0, excluded_reason, now,
                ),
            )
            if included:
                conn.execute(
                    "UPDATE sovereign_long_term_memory_items SET last_used_at = ? WHERE long_term_memory_id = ?",
                    (now, long_term_memory_id),
                )
            row = conn.execute(
                "SELECT * FROM sovereign_long_term_memory_use_records WHERE use_record_id = ?",
                (rec_id,),
            ).fetchone()
            d = dict(row)
            d["included"] = bool(d["included"])
            return d

    def list_use_records(self, *, user_profile_id: str | None = None, session_id: str | None = None) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if user_profile_id:
            clauses.append("user_profile_id = ?")
            params.append(user_profile_id)
        if session_id:
            clauses.append("session_id = ?")
            params.append(session_id)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM sovereign_long_term_memory_use_records {where} ORDER BY created_at DESC",
                tuple(params),
            ).fetchall()
            out: list[dict[str, Any]] = []
            for r in rows:
                d = dict(r)
                d["included"] = bool(d["included"])
                out.append(d)
            return out

    # ── Export & Import Records ──────────────────────────────────────────────

    def record_export(self, *, user_profile_id: str, export_format: str, item_count: int, content_digest: str) -> dict[str, Any]:
        export_id = f"ltmexp_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_long_term_memory_exports (
                    export_id, user_profile_id, export_format, item_count, content_digest, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (export_id, user_profile_id, export_format, item_count, content_digest, now),
            )
            row = conn.execute(
                "SELECT * FROM sovereign_long_term_memory_exports WHERE export_id = ?",
                (export_id,),
            ).fetchone()
            return dict(row)

    def record_import(
        self,
        *,
        user_profile_id: str,
        import_format: str,
        total_candidates: int,
        imported_count: int,
        skipped_count: int,
        blocked_count: int,
        content_digest: str,
    ) -> dict[str, Any]:
        import_id = f"ltmimp_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_long_term_memory_imports (
                    import_id, user_profile_id, import_format, total_candidates,
                    imported_count, skipped_count, blocked_count, content_digest, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    import_id, user_profile_id, import_format, total_candidates,
                    imported_count, skipped_count, blocked_count, content_digest, now,
                ),
            )
            row = conn.execute(
                "SELECT * FROM sovereign_long_term_memory_imports WHERE import_id = ?",
                (import_id,),
            ).fetchone()
            return dict(row)
