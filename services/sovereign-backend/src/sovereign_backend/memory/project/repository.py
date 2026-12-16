"""
SQLite repository for Step 60: Project and Workspace Memory.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.database.connection import open_connection
from sovereign_backend.memory.project.models import (
    DEFAULT_PROJECT_BUDGET_RATIO,
    HARD_MAX_COMBINED_BUDGET_RATIO,
    PROJECT_MEMORY_POLICY_VERSION,
    utc_now_iso,
)
from sovereign_backend.memory.project.settings import normalize_project_settings


class ProjectMemoryRepository:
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
                "SELECT policy_version_id FROM sovereign_project_memory_policy_versions WHERE version = ?",
                (PROJECT_MEMORY_POLICY_VERSION,),
            ).fetchone()
            if row is None:
                conn.execute(
                    "INSERT INTO sovereign_project_memory_policy_versions (policy_version_id, version, created_at) VALUES (?, ?, ?)",
                    (str(uuid.uuid4()), PROJECT_MEMORY_POLICY_VERSION, utc_now_iso()),
                )

    def get_settings(self, project_id: str) -> dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_project_memory_settings WHERE project_id = ?",
                (project_id,),
            ).fetchone()
            if row is None:
                now = utc_now_iso()
                conn.execute(
                    """
                    INSERT INTO sovereign_project_memory_settings
                        (project_id, enabled, automatic_context_use, project_budget_ratio,
                         combined_budget_ratio, archived, revision, updated_at)
                    VALUES (?, 1, 1, ?, ?, 0, 1, ?)
                    """,
                    (project_id, DEFAULT_PROJECT_BUDGET_RATIO, HARD_MAX_COMBINED_BUDGET_RATIO, now),
                )
                conn.commit()
                row = conn.execute(
                    "SELECT * FROM sovereign_project_memory_settings WHERE project_id = ?",
                    (project_id,),
                ).fetchone()
            return normalize_project_settings(dict(row))

    def update_settings(self, project_id: str, **updates: Any) -> dict[str, Any]:
        cur = self.get_settings(project_id)
        merged = normalize_project_settings({**cur, **updates, "project_id": project_id, "updated_at": utc_now_iso()})
        new_rev = int(cur["revision"]) + 1
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_project_memory_settings
                SET enabled = ?, automatic_context_use = ?, project_budget_ratio = ?,
                    combined_budget_ratio = ?, archived = ?, revision = ?, updated_at = ?
                WHERE project_id = ?
                """,
                (
                    1 if merged["enabled"] else 0,
                    1 if merged["automatic_context_use"] else 0,
                    merged["project_budget_ratio"],
                    merged["combined_budget_ratio"],
                    1 if merged["archived"] else 0,
                    new_rev,
                    merged["updated_at"],
                    project_id,
                ),
            )
        return self.get_settings(project_id)

    def _hydrate_item(self, row: sqlite3.Row | None) -> dict[str, Any] | None:
        if row is None:
            return None
        d = dict(row)
        d["structured_value"] = json.loads(d.pop("structured_value_json", "{}") or "{}")
        d["source_references"] = json.loads(d.pop("source_references_json", "[]") or "[]")
        return d

    def create_item(self, **kwargs: Any) -> dict[str, Any]:
        item_id = f"pmem_{uuid.uuid4().hex[:16]}"
        rev_id = f"pmrev_{uuid.uuid4().hex[:16]}"
        src_id = f"pmsrc_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        sv_json = json.dumps(kwargs.get("structured_value") or {}, sort_keys=True)
        refs_json = json.dumps(kwargs.get("source_references") or [])
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_project_memory_items (
                    project_memory_id, project_id, scope_type, workspace_id, repository_id,
                    category, title, safe_summary, structured_value_json, source_type,
                    source_references_json, priority, context_eligibility, verification_state,
                    confidence, staleness_state, status, revision, created_at, updated_at, expires_at, last_used_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'current', 'active', 1, ?, ?, ?, NULL)
                """,
                (
                    item_id, kwargs["project_id"], kwargs["scope_type"], kwargs.get("workspace_id"),
                    kwargs.get("repository_id"), kwargs["category"], kwargs["title"],
                    kwargs["safe_summary"], sv_json, kwargs["source_type"], refs_json,
                    kwargs["priority"], kwargs["context_eligibility"], kwargs.get("verification_state", "user-approved"),
                    kwargs.get("confidence", "medium"), now, now, kwargs.get("expires_at"),
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_project_memory_item_revisions (
                    revision_id, project_memory_id, project_id, revision, title, safe_summary,
                    structured_value_json, priority, context_eligibility, verification_state,
                    confidence, staleness_state, status, expires_at, change_reason, created_at
                ) VALUES (?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, 'current', 'active', ?, 'initial_creation', ?)
                """,
                (
                    rev_id, item_id, kwargs["project_id"], kwargs["title"], kwargs["safe_summary"],
                    sv_json, kwargs["priority"], kwargs["context_eligibility"],
                    kwargs.get("verification_state", "user-approved"), kwargs.get("confidence", "medium"),
                    kwargs.get("expires_at"), now,
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_project_memory_sources (
                    source_id, project_memory_id, project_id, source_type, source_session_id,
                    source_session_item_id, source_execution_id, source_repository_id,
                    source_artifact_id, source_import_id, note, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    src_id, item_id, kwargs["project_id"], kwargs["source_type"],
                    kwargs.get("source_session_id"), kwargs.get("source_session_item_id"),
                    kwargs.get("source_execution_id"), kwargs.get("repository_id"),
                    kwargs.get("source_artifact_id"), kwargs.get("source_import_id"),
                    kwargs.get("source_note", ""), now,
                ),
            )
        return self.get_item(kwargs["project_id"], item_id)  # type: ignore[return-value]

    def get_item(self, project_id: str, project_memory_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_project_memory_items WHERE project_id = ? AND project_memory_id = ?",
                (project_id, project_memory_id),
            ).fetchone()
            return self._hydrate_item(row)

    def list_items(
        self,
        project_id: str,
        *,
        scope_type: str | None = None,
        workspace_id: str | None = None,
        repository_id: str | None = None,
        category: str | None = None,
        status: str | None = None,
        include_deleted: bool = False,
    ) -> list[dict[str, Any]]:
        clauses = ["project_id = ?"]
        params: list[Any] = [project_id]
        if not include_deleted and status != "deleted":
            clauses.append("status != 'deleted'")
        if scope_type:
            clauses.append("scope_type = ?")
            params.append(scope_type)
        if workspace_id:
            clauses.append("workspace_id = ?")
            params.append(workspace_id)
        if repository_id:
            clauses.append("repository_id = ?")
            params.append(repository_id)
        if category:
            clauses.append("category = ?")
            params.append(category)
        if status:
            clauses.append("status = ?")
            params.append(status)
        sql = f"SELECT * FROM sovereign_project_memory_items WHERE {' AND '.join(clauses)} ORDER BY priority DESC, updated_at DESC"
        with self._connect() as conn:
            rows = conn.execute(sql, tuple(params)).fetchall()
            return [self._hydrate_item(r) for r in rows if r is not None]  # type: ignore[misc]

    def update_item(
        self,
        project_id: str,
        project_memory_id: str,
        *,
        expected_revision: int | None = None,
        change_reason: str = "user_edit",
        **fields: Any,
    ) -> dict[str, Any]:
        cur = self.get_item(project_id, project_memory_id)
        if cur is None:
            raise KeyError(f"Project memory '{project_memory_id}' not found in project '{project_id}'.")
        if expected_revision is not None and int(cur["revision"]) != int(expected_revision):
            raise ValueError(f"Revision conflict: expected {expected_revision}, actual {cur['revision']}.")
        new_rev = int(cur["revision"]) + 1
        now = utc_now_iso()
        merged = {
            "title": fields.get("title", cur["title"]),
            "safe_summary": fields.get("safe_summary", cur["safe_summary"]),
            "structured_value": fields.get("structured_value", cur["structured_value"]),
            "priority": fields.get("priority", cur["priority"]),
            "context_eligibility": fields.get("context_eligibility", cur["context_eligibility"]),
            "verification_state": fields.get("verification_state", cur["verification_state"]),
            "confidence": fields.get("confidence", cur["confidence"]),
            "staleness_state": fields.get("staleness_state", cur["staleness_state"]),
            "status": fields.get("status", cur["status"]),
            "expires_at": fields.get("expires_at", cur["expires_at"]),
        }
        sv_json = json.dumps(merged["structured_value"] or {}, sort_keys=True)
        rev_id = f"pmrev_{uuid.uuid4().hex[:16]}"
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_project_memory_items
                SET title = ?, safe_summary = ?, structured_value_json = ?, priority = ?,
                    context_eligibility = ?, verification_state = ?, confidence = ?,
                    staleness_state = ?, status = ?, revision = ?, expires_at = ?, updated_at = ?
                WHERE project_id = ? AND project_memory_id = ?
                """,
                (
                    merged["title"], merged["safe_summary"], sv_json, merged["priority"],
                    merged["context_eligibility"], merged["verification_state"], merged["confidence"],
                    merged["staleness_state"], merged["status"], new_rev, merged["expires_at"],
                    now, project_id, project_memory_id,
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_project_memory_item_revisions (
                    revision_id, project_memory_id, project_id, revision, title, safe_summary,
                    structured_value_json, priority, context_eligibility, verification_state,
                    confidence, staleness_state, status, expires_at, change_reason, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rev_id, project_memory_id, project_id, new_rev, merged["title"],
                    merged["safe_summary"], sv_json, merged["priority"], merged["context_eligibility"],
                    merged["verification_state"], merged["confidence"], merged["staleness_state"],
                    merged["status"], merged["expires_at"], change_reason, now,
                ),
            )
        return self.get_item(project_id, project_memory_id)  # type: ignore[return-value]

    # ── Promotions ───────────────────────────────────────────────────────────

    def create_promotion(self, **kwargs: Any) -> dict[str, Any]:
        pid = f"pmpromo_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        status = kwargs.get("status", "pending")
        decided = now if status in {"approved", "rejected"} else None
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_project_memory_promotions (
                    promotion_id, project_id, scope_type, workspace_id, repository_id,
                    source_session_id, source_session_item_id, project_memory_id, status,
                    proposed_category, proposed_title, proposed_summary, rejection_reason,
                    created_at, decided_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    pid, kwargs["project_id"], kwargs["scope_type"], kwargs.get("workspace_id"),
                    kwargs.get("repository_id"), kwargs["source_session_id"],
                    kwargs["source_session_item_id"], kwargs.get("project_memory_id"),
                    status, kwargs["proposed_category"], kwargs["proposed_title"],
                    kwargs["proposed_summary"], kwargs.get("rejection_reason"), now, decided,
                ),
            )
        return self.get_promotion(kwargs["project_id"], pid)  # type: ignore[return-value]

    def get_promotion(self, project_id: str, promotion_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_project_memory_promotions WHERE project_id = ? AND promotion_id = ?",
                (project_id, promotion_id),
            ).fetchone()
            return dict(row) if row else None

    def list_promotions(self, project_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_project_memory_promotions WHERE project_id = ? ORDER BY created_at DESC",
                (project_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def update_promotion(self, project_id: str, promotion_id: str, **fields: Any) -> dict[str, Any]:
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_project_memory_promotions
                SET status = ?, project_memory_id = COALESCE(?, project_memory_id),
                    rejection_reason = COALESCE(?, rejection_reason), decided_at = ?
                WHERE project_id = ? AND promotion_id = ?
                """,
                (
                    fields["status"], fields.get("project_memory_id"),
                    fields.get("rejection_reason"), now, project_id, promotion_id,
                ),
            )
        return self.get_promotion(project_id, promotion_id)  # type: ignore[return-value]

    # ── Architecture Decisions ───────────────────────────────────────────────

    def _hydrate_decision(self, row: sqlite3.Row | None) -> dict[str, Any] | None:
        if row is None:
            return None
        d = dict(row)
        d["alternatives"] = json.loads(d.pop("alternatives_json", "[]") or "[]")
        d["related_artifacts"] = json.loads(d.pop("related_artifacts_json", "[]") or "[]")
        d["related_repositories"] = json.loads(d.pop("related_repositories_json", "[]") or "[]")
        d["approved_by_user"] = bool(d["approved_by_user"])
        return d

    def create_decision(self, **kwargs: Any) -> dict[str, Any]:
        did = f"adr_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        status = kwargs.get("status", "proposed")
        effective_at = now if status == "accepted" else None
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_project_architecture_decisions (
                    decision_id, project_id, scope_type, workspace_id, repository_id,
                    title, status, context, decision, consequences, alternatives_json,
                    related_artifacts_json, related_repositories_json, approved_by_user,
                    effective_at, superseded_by, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, 1, ?, ?)
                """,
                (
                    did, kwargs["project_id"], kwargs.get("scope_type", "project"),
                    kwargs.get("workspace_id"), kwargs.get("repository_id"),
                    kwargs["title"], status, kwargs["context"], kwargs["decision"],
                    kwargs.get("consequences", ""),
                    json.dumps(kwargs.get("alternatives") or []),
                    json.dumps(kwargs.get("related_artifacts") or []),
                    json.dumps(kwargs.get("related_repositories") or []),
                    1 if status == "accepted" or kwargs.get("approved_by_user") else 0,
                    effective_at, now, now,
                ),
            )
        return self.get_decision(kwargs["project_id"], did)  # type: ignore[return-value]

    def get_decision(self, project_id: str, decision_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_project_architecture_decisions WHERE project_id = ? AND decision_id = ?",
                (project_id, decision_id),
            ).fetchone()
            return self._hydrate_decision(row)

    def list_decisions(self, project_id: str, *, status: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if status:
                rows = conn.execute(
                    "SELECT * FROM sovereign_project_architecture_decisions WHERE project_id = ? AND status = ? ORDER BY updated_at DESC",
                    (project_id, status),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_project_architecture_decisions WHERE project_id = ? ORDER BY updated_at DESC",
                    (project_id,),
                ).fetchall()
            return [self._hydrate_decision(r) for r in rows if r is not None]  # type: ignore[misc]

    def update_decision(self, project_id: str, decision_id: str, **fields: Any) -> dict[str, Any]:
        cur = self.get_decision(project_id, decision_id)
        if cur is None:
            raise KeyError(f"Decision '{decision_id}' not found.")
        now = utc_now_iso()
        new_status = fields.get("status", cur["status"])
        eff = cur["effective_at"] or (now if new_status == "accepted" else None)
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_project_architecture_decisions
                SET title = ?, status = ?, context = ?, decision = ?, consequences = ?,
                    approved_by_user = ?, effective_at = ?, superseded_by = ?,
                    revision = ?, updated_at = ?
                WHERE project_id = ? AND decision_id = ?
                """,
                (
                    fields.get("title", cur["title"]), new_status,
                    fields.get("context", cur["context"]), fields.get("decision", cur["decision"]),
                    fields.get("consequences", cur["consequences"]),
                    1 if (new_status == "accepted" or fields.get("approved_by_user", cur["approved_by_user"])) else 0,
                    eff, fields.get("superseded_by", cur["superseded_by"]),
                    int(cur["revision"]) + 1, now, project_id, decision_id,
                ),
            )
        return self.get_decision(project_id, decision_id)  # type: ignore[return-value]

    # ── Conflicts, Staleness, Use Records, Exports, Imports ──────────────────

    def create_conflict(self, **kwargs: Any) -> dict[str, Any]:
        cid = f"pmconf_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_project_memory_conflicts (
                    conflict_id, project_id, memory_item_a_id, memory_item_b_id,
                    user_memory_item_id, conflict_type, reason, resolution_state, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 'open', ?)
                """,
                (
                    cid, kwargs["project_id"], kwargs["memory_item_a_id"],
                    kwargs.get("memory_item_b_id"), kwargs.get("user_memory_item_id"),
                    kwargs["conflict_type"], kwargs["reason"], now,
                ),
            )
        return self.get_conflict(kwargs["project_id"], cid)  # type: ignore[return-value]

    def get_conflict(self, project_id: str, conflict_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_project_memory_conflicts WHERE project_id = ? AND conflict_id = ?",
                (project_id, conflict_id),
            ).fetchone()
            return dict(row) if row else None

    def list_conflicts(self, project_id: str, *, resolution_state: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if resolution_state:
                rows = conn.execute(
                    "SELECT * FROM sovereign_project_memory_conflicts WHERE project_id = ? AND resolution_state = ? ORDER BY created_at DESC",
                    (project_id, resolution_state),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_project_memory_conflicts WHERE project_id = ? ORDER BY created_at DESC",
                    (project_id,),
                ).fetchall()
            return [dict(r) for r in rows]

    def resolve_conflict(self, project_id: str, conflict_id: str, **fields: Any) -> dict[str, Any]:
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_project_memory_conflicts
                SET resolution_state = ?, winning_memory_id = ?, resolution_note = ?, resolved_at = ?
                WHERE project_id = ? AND conflict_id = ?
                """,
                (
                    fields["resolution_state"], fields.get("winning_memory_id"),
                    fields.get("resolution_note", ""), now, project_id, conflict_id,
                ),
            )
        res = self.get_conflict(project_id, conflict_id)
        if res is None:
            raise KeyError(f"Conflict '{conflict_id}' not found.")
        return res

    def record_staleness_check(self, **kwargs: Any) -> dict[str, Any]:
        cid = f"pmchk_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_project_memory_staleness_checks (
                    check_id, project_id, project_memory_id, previous_state, new_state,
                    reason, referenced_repo_rev, current_repo_rev,
                    referenced_artifact_rev, current_artifact_rev, checked_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cid, kwargs["project_id"], kwargs["project_memory_id"],
                    kwargs["previous_state"], kwargs["new_state"], kwargs["reason"],
                    kwargs.get("referenced_repo_rev"), kwargs.get("current_repo_rev"),
                    kwargs.get("referenced_artifact_rev"), kwargs.get("current_artifact_rev"), now,
                ),
            )
            row = conn.execute(
                "SELECT * FROM sovereign_project_memory_staleness_checks WHERE check_id = ?",
                (cid,),
            ).fetchone()
            return dict(row)

    def record_use(self, **kwargs: Any) -> dict[str, Any]:
        uid = f"pmuse_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_project_memory_use_records (
                    project_memory_use_id, project_id, project_memory_id, task_request_id,
                    session_id, agent_id, skill_id, selection_reason, staleness_state,
                    token_estimate, included, excluded_reason, used_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    uid, kwargs["project_id"], kwargs["project_memory_id"],
                    kwargs.get("task_request_id"), kwargs.get("session_id"),
                    kwargs.get("agent_id"), kwargs.get("skill_id"),
                    kwargs["selection_reason"], kwargs["staleness_state"],
                    kwargs.get("token_estimate", 0), 1 if kwargs.get("included", True) else 0,
                    kwargs.get("excluded_reason"), now,
                ),
            )
            if kwargs.get("included", True):
                conn.execute(
                    "UPDATE sovereign_project_memory_items SET last_used_at = ? WHERE project_memory_id = ?",
                    (now, kwargs["project_memory_id"]),
                )
            row = conn.execute(
                "SELECT * FROM sovereign_project_memory_use_records WHERE project_memory_use_id = ?",
                (uid,),
            ).fetchone()
            d = dict(row)
            d["included"] = bool(d["included"])
            return d

    def list_use_records(self, project_id: str, *, session_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if session_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_project_memory_use_records WHERE project_id = ? AND session_id = ? ORDER BY used_at DESC",
                    (project_id, session_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_project_memory_use_records WHERE project_id = ? ORDER BY used_at DESC",
                    (project_id,),
                ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["included"] = bool(d["included"])
                out.append(d)
            return out

    def record_export(self, *, project_id: str, export_format: str, item_count: int, decision_count: int, content_digest: str) -> dict[str, Any]:
        eid = f"pmexp_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_project_memory_exports (
                    export_id, project_id, export_format, item_count, decision_count, content_digest, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (eid, project_id, export_format, item_count, decision_count, content_digest, now),
            )
            row = conn.execute(
                "SELECT * FROM sovereign_project_memory_exports WHERE export_id = ?",
                (eid,),
            ).fetchone()
            return dict(row)

    def record_import(self, *, project_id: str, import_format: str, total_candidates: int, imported_count: int, skipped_count: int, blocked_count: int, content_digest: str) -> dict[str, Any]:
        iid = f"pmimp_{uuid.uuid4().hex[:16]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_project_memory_imports (
                    import_id, project_id, import_format, total_candidates,
                    imported_count, skipped_count, blocked_count, content_digest, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (iid, project_id, import_format, total_candidates, imported_count, skipped_count, blocked_count, content_digest, now),
            )
            row = conn.execute(
                "SELECT * FROM sovereign_project_memory_imports WHERE import_id = ?",
                (iid,),
            ).fetchone()
            return dict(row)
