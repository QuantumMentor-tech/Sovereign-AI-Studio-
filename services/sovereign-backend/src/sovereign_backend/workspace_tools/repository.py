"""
SQLite repository for Step 52: Safe File and Workspace Tools.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from sovereign_backend.workspace_tools.models import (
    ChangeOperationRecord,
    ChangeProposalItemRecord,
    ChangeProposalRecord,
    ChangeSnapshotRecord,
    QuarantineItemRecord,
    RollbackOperationRecord,
    WorkspaceRootRecord,
)


class WorkspaceToolsRepository:
    def __init__(self, db_path: str | Path) -> None:
        self._db_path = Path(db_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # ── Roots ────────────────────────────────────────────────────────────────

    def create_root(self, root: WorkspaceRootRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_workspace_roots (
                    workspace_root_id, project_id, workspace_id, safe_name,
                    private_canonical_path, platform, availability_state,
                    policy_version, revision, created_at, updated_at, last_validated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    root.workspace_root_id, root.project_id, root.workspace_id,
                    root.safe_name, root.private_canonical_path, root.platform,
                    root.availability_state, root.policy_version, root.revision,
                    root.created_at, root.updated_at, root.last_validated_at,
                ),
            )
            conn.commit()

    def get_root(self, workspace_root_id: str) -> WorkspaceRootRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_workspace_roots WHERE workspace_root_id = ?",
                (workspace_root_id,),
            ).fetchone()
            return self._row_to_root(r) if r else None

    def list_roots(self, *, project_id: str | None = None, workspace_id: str | None = None) -> list[WorkspaceRootRecord]:
        clauses: list[str] = []
        params: list[str] = []
        if project_id:
            clauses.append("project_id = ?")
            params.append(project_id)
        if workspace_id:
            clauses.append("workspace_id = ?")
            params.append(workspace_id)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM sovereign_workspace_roots {where} ORDER BY created_at DESC",
                params,
            ).fetchall()
            return [self._row_to_root(r) for r in rows]

    def update_root_state(
        self,
        workspace_root_id: str,
        *,
        availability_state: str,
        updated_at: str,
        last_validated_at: str | None = None,
        expected_revision: int | None = None,
    ) -> WorkspaceRootRecord:
        with self._connect() as conn:
            if expected_revision is not None:
                cur = conn.execute(
                    """
                    UPDATE sovereign_workspace_roots
                    SET availability_state = ?, revision = revision + 1, updated_at = ?, last_validated_at = COALESCE(?, last_validated_at)
                    WHERE workspace_root_id = ? AND revision = ?
                    """,
                    (availability_state, updated_at, last_validated_at, workspace_root_id, expected_revision),
                )
                if (cur.rowcount or 0) == 0:
                    raise ValueError("Workspace root revision conflict.")
            else:
                conn.execute(
                    """
                    UPDATE sovereign_workspace_roots
                    SET availability_state = ?, updated_at = ?, last_validated_at = COALESCE(?, last_validated_at)
                    WHERE workspace_root_id = ?
                    """,
                    (availability_state, updated_at, last_validated_at, workspace_root_id),
                )
            conn.commit()
        root = self.get_root(workspace_root_id)
        assert root is not None
        return root

    # ── Proposals ────────────────────────────────────────────────────────────

    def create_proposal(self, prop: ChangeProposalRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_workspace_change_proposals (
                    change_proposal_id, workspace_root_id, operation_kind, state,
                    safe_summary, risk_level, required_permissions_json,
                    expected_revisions_json, preview_json, expires_at, revision,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    prop.change_proposal_id, prop.workspace_root_id, prop.operation_kind,
                    prop.state, prop.safe_summary, prop.risk_level,
                    prop.required_permissions_json, prop.expected_revisions_json,
                    prop.preview_json, prop.expires_at, prop.revision,
                    prop.created_at, prop.updated_at,
                ),
            )
            for item in prop.items:
                conn.execute(
                    """
                    INSERT INTO sovereign_workspace_change_proposal_items (
                        item_id, change_proposal_id, relative_path, destination_relative_path,
                        item_action, old_digest, new_digest, unified_diff,
                        new_content_text, changed_line_count
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item.item_id, item.change_proposal_id, item.relative_path,
                        item.destination_relative_path, item.item_action,
                        item.old_digest, item.new_digest, item.unified_diff,
                        item.new_content_text, item.changed_line_count,
                    ),
                )
            conn.commit()

    def get_proposal(self, proposal_id: str) -> ChangeProposalRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_workspace_change_proposals WHERE change_proposal_id = ?",
                (proposal_id,),
            ).fetchone()
            if not r:
                return None
            items_rows = conn.execute(
                "SELECT * FROM sovereign_workspace_change_proposal_items WHERE change_proposal_id = ?",
                (proposal_id,),
            ).fetchall()
            items = [
                ChangeProposalItemRecord(
                    item_id=ir["item_id"],
                    change_proposal_id=ir["change_proposal_id"],
                    relative_path=ir["relative_path"],
                    destination_relative_path=ir["destination_relative_path"],
                    item_action=ir["item_action"],
                    old_digest=ir["old_digest"],
                    new_digest=ir["new_digest"],
                    unified_diff=ir["unified_diff"],
                    new_content_text=ir["new_content_text"],
                    changed_line_count=ir["changed_line_count"],
                )
                for ir in items_rows
            ]
            return self._row_to_proposal(r, items)

    def list_proposals(self, *, workspace_root_id: str | None = None, state: str | None = None) -> list[ChangeProposalRecord]:
        clauses: list[str] = []
        params: list[str] = []
        if workspace_root_id:
            clauses.append("workspace_root_id = ?")
            params.append(workspace_root_id)
        if state:
            clauses.append("state = ?")
            params.append(state)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM sovereign_workspace_change_proposals {where} ORDER BY created_at DESC LIMIT 100",
                params,
            ).fetchall()
            return [self._row_to_proposal(r, []) for r in rows]

    def update_proposal_state(
        self,
        proposal_id: str,
        *,
        state: str,
        expected_revision: int,
        updated_at: str,
    ) -> ChangeProposalRecord:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_workspace_change_proposals
                SET state = ?, revision = revision + 1, updated_at = ?
                WHERE change_proposal_id = ? AND revision = ?
                """,
                (state, updated_at, proposal_id, expected_revision),
            )
            if (cur.rowcount or 0) == 0:
                raise ValueError("Change proposal revision conflict.")
            conn.commit()
        prop = self.get_proposal(proposal_id)
        assert prop is not None
        return prop

    # ── Operations, Snapshots, Quarantine, Rollbacks ─────────────────────────

    def create_snapshot(self, snap: ChangeSnapshotRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_workspace_change_snapshots (
                    snapshot_id, workspace_root_id, operation_kind, original_relative_path,
                    destination_relative_path, prior_existed, prior_bytes_b64,
                    prior_digest, post_digest, byte_size, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    snap.snapshot_id, snap.workspace_root_id, snap.operation_kind,
                    snap.original_relative_path, snap.destination_relative_path,
                    1 if snap.prior_existed else 0, snap.prior_bytes_b64,
                    snap.prior_digest, snap.post_digest, snap.byte_size, snap.created_at,
                ),
            )
            conn.commit()

    def get_snapshot(self, snapshot_id: str) -> ChangeSnapshotRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_workspace_change_snapshots WHERE snapshot_id = ?",
                (snapshot_id,),
            ).fetchone()
            if not r:
                return None
            return ChangeSnapshotRecord(
                snapshot_id=r["snapshot_id"],
                workspace_root_id=r["workspace_root_id"],
                operation_kind=r["operation_kind"],
                original_relative_path=r["original_relative_path"],
                destination_relative_path=r["destination_relative_path"],
                prior_existed=bool(r["prior_existed"]),
                prior_bytes_b64=r["prior_bytes_b64"],
                prior_digest=r["prior_digest"],
                post_digest=r["post_digest"],
                byte_size=r["byte_size"],
                created_at=r["created_at"],
            )

    def get_snapshot_usage(self, workspace_root_id: str) -> tuple[int, int]:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT COUNT(*) AS cnt, COALESCE(SUM(byte_size), 0) AS total FROM sovereign_workspace_change_snapshots WHERE workspace_root_id = ?",
                (workspace_root_id,),
            ).fetchone()
            return int(r["cnt"]), int(r["total"])

    def record_operation(self, op: ChangeOperationRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_workspace_change_operations (
                    change_operation_id, change_proposal_id, workspace_root_id, operation_kind,
                    relative_path, state, authorization_grant_id, snapshot_id,
                    pre_digest, post_digest, started_at, completed_at, failure_code,
                    trace_id, span_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    op.change_operation_id, op.change_proposal_id, op.workspace_root_id,
                    op.operation_kind, op.relative_path, op.state, op.authorization_grant_id,
                    op.snapshot_id, op.pre_digest, op.post_digest, op.started_at,
                    op.completed_at, op.failure_code, op.trace_id, op.span_id, op.created_at,
                ),
            )
            conn.commit()

    def get_operation(self, operation_id: str) -> ChangeOperationRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_workspace_change_operations WHERE change_operation_id = ?",
                (operation_id,),
            ).fetchone()
            return self._row_to_op(r) if r else None

    def list_operations(self, *, workspace_root_id: str | None = None) -> list[ChangeOperationRecord]:
        with self._connect() as conn:
            if workspace_root_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_workspace_change_operations WHERE workspace_root_id = ? ORDER BY created_at DESC LIMIT 100",
                    (workspace_root_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_workspace_change_operations ORDER BY created_at DESC LIMIT 100"
                ).fetchall()
            return [self._row_to_op(r) for r in rows]

    def create_quarantine_item(self, item: QuarantineItemRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_workspace_quarantine_items (
                    quarantine_id, workspace_root_id, original_relative_path, item_kind,
                    quarantine_storage_name, content_sha256, byte_size, state,
                    quarantined_at, restored_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item.quarantine_id, item.workspace_root_id, item.original_relative_path,
                    item.item_kind, item.quarantine_storage_name, item.content_sha256,
                    item.byte_size, item.state, item.quarantined_at, item.restored_at,
                ),
            )
            conn.commit()

    def get_quarantine_item(self, quarantine_id: str) -> QuarantineItemRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_workspace_quarantine_items WHERE quarantine_id = ?",
                (quarantine_id,),
            ).fetchone()
            return self._row_to_quarantine(r) if r else None

    def list_quarantine_items(self, *, workspace_root_id: str | None = None) -> list[QuarantineItemRecord]:
        with self._connect() as conn:
            if workspace_root_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_workspace_quarantine_items WHERE workspace_root_id = ? ORDER BY quarantined_at DESC LIMIT 100",
                    (workspace_root_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_workspace_quarantine_items ORDER BY quarantined_at DESC LIMIT 100"
                ).fetchall()
            return [self._row_to_quarantine(r) for r in rows]

    def mark_quarantine_restored(self, quarantine_id: str, restored_at: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE sovereign_workspace_quarantine_items SET state = 'restored', restored_at = ? WHERE quarantine_id = ?",
                (restored_at, quarantine_id),
            )
            conn.commit()

    def record_rollback_operation(self, rb: RollbackOperationRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_workspace_rollback_operations (
                    rollback_operation_id, change_operation_id, workspace_root_id,
                    snapshot_id, authorization_grant_id, state, failure_code,
                    created_at, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rb.rollback_operation_id, rb.change_operation_id, rb.workspace_root_id,
                    rb.snapshot_id, rb.authorization_grant_id, rb.state, rb.failure_code,
                    rb.created_at, rb.completed_at,
                ),
            )
            conn.commit()

    @staticmethod
    def _row_to_root(r: sqlite3.Row) -> WorkspaceRootRecord:
        return WorkspaceRootRecord(
            workspace_root_id=r["workspace_root_id"],
            project_id=r["project_id"],
            workspace_id=r["workspace_id"],
            safe_name=r["safe_name"],
            private_canonical_path=r["private_canonical_path"],
            platform=r["platform"],
            availability_state=r["availability_state"],
            policy_version=r["policy_version"],
            revision=r["revision"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
            last_validated_at=r["last_validated_at"],
        )

    @staticmethod
    def _row_to_proposal(r: sqlite3.Row, items: list[ChangeProposalItemRecord]) -> ChangeProposalRecord:
        return ChangeProposalRecord(
            change_proposal_id=r["change_proposal_id"],
            workspace_root_id=r["workspace_root_id"],
            operation_kind=r["operation_kind"],
            state=r["state"],
            safe_summary=r["safe_summary"],
            risk_level=r["risk_level"],
            required_permissions_json=r["required_permissions_json"],
            expected_revisions_json=r["expected_revisions_json"],
            preview_json=r["preview_json"],
            expires_at=r["expires_at"],
            revision=r["revision"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
            items=items,
        )

    @staticmethod
    def _row_to_op(r: sqlite3.Row) -> ChangeOperationRecord:
        return ChangeOperationRecord(
            change_operation_id=r["change_operation_id"],
            change_proposal_id=r["change_proposal_id"],
            workspace_root_id=r["workspace_root_id"],
            operation_kind=r["operation_kind"],
            relative_path=r["relative_path"],
            state=r["state"],
            authorization_grant_id=r["authorization_grant_id"],
            snapshot_id=r["snapshot_id"],
            pre_digest=r["pre_digest"],
            post_digest=r["post_digest"],
            started_at=r["started_at"],
            completed_at=r["completed_at"],
            failure_code=r["failure_code"],
            trace_id=r["trace_id"],
            span_id=r["span_id"],
            created_at=r["created_at"],
        )

    @staticmethod
    def _row_to_quarantine(r: sqlite3.Row) -> QuarantineItemRecord:
        return QuarantineItemRecord(
            quarantine_id=r["quarantine_id"],
            workspace_root_id=r["workspace_root_id"],
            original_relative_path=r["original_relative_path"],
            item_kind=r["item_kind"],
            quarantine_storage_name=r["quarantine_storage_name"],
            content_sha256=r["content_sha256"],
            byte_size=r["byte_size"],
            state=r["state"],
            quarantined_at=r["quarantined_at"],
            restored_at=r["restored_at"],
        )
