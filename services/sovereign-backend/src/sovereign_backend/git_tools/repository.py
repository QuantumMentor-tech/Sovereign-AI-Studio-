"""
SQLite repository for Step 54: Git and Repository Management Tools.
"""
from __future__ import annotations

import sqlite3
import uuid
from pathlib import Path

from sovereign_backend.git_tools.models import (
    GitOperationRecord,
    GitProposalRecord,
    GitRepositoryRecord,
)


class GitToolsRepository:
    def __init__(self, db_path: str | Path) -> None:
        self._db_path = Path(db_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # ── Repositories ─────────────────────────────────────────────────────────

    def upsert_repository(self, rec: GitRepositoryRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_git_repositories (
                    repository_id, workspace_root_id, project_id, workspace_id,
                    safe_name, relative_repository_root, repository_state,
                    current_branch, head_commit, git_version, policy_version,
                    revision, created_at, updated_at, last_validated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(repository_id) DO UPDATE SET
                    repository_state = excluded.repository_state,
                    current_branch = excluded.current_branch,
                    head_commit = excluded.head_commit,
                    git_version = excluded.git_version,
                    updated_at = excluded.updated_at,
                    last_validated_at = excluded.last_validated_at
                """,
                (
                    rec.repository_id, rec.workspace_root_id, rec.project_id,
                    rec.workspace_id, rec.safe_name, rec.relative_repository_root,
                    rec.repository_state, rec.current_branch, rec.head_commit,
                    rec.git_version, rec.policy_version, rec.revision,
                    rec.created_at, rec.updated_at, rec.last_validated_at,
                ),
            )
            conn.commit()

    def get_repository(self, repository_id: str) -> GitRepositoryRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_git_repositories WHERE repository_id = ?",
                (repository_id,),
            ).fetchone()
            return self._row_to_repo(r) if r else None

    def find_by_workspace_rel(self, workspace_root_id: str, rel_root: str) -> GitRepositoryRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_git_repositories WHERE workspace_root_id = ? AND relative_repository_root = ?",
                (workspace_root_id, rel_root),
            ).fetchone()
            return self._row_to_repo(r) if r else None

    def list_repositories(self, *, workspace_root_id: str | None = None) -> list[GitRepositoryRecord]:
        with self._connect() as conn:
            if workspace_root_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_git_repositories WHERE workspace_root_id = ? ORDER BY created_at DESC",
                    (workspace_root_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_git_repositories ORDER BY created_at DESC"
                ).fetchall()
            return [self._row_to_repo(r) for r in rows]

    def update_repository_state(
        self,
        repository_id: str,
        *,
        repository_state: str,
        current_branch: str | None,
        head_commit: str | None,
        updated_at: str,
        last_validated_at: str | None = None,
        expected_revision: int | None = None,
    ) -> GitRepositoryRecord:
        with self._connect() as conn:
            if expected_revision is not None:
                cur = conn.execute(
                    """
                    UPDATE sovereign_git_repositories
                    SET repository_state = ?, current_branch = ?, head_commit = ?,
                        revision = revision + 1, updated_at = ?, last_validated_at = COALESCE(?, last_validated_at)
                    WHERE repository_id = ? AND revision = ?
                    """,
                    (
                        repository_state, current_branch, head_commit,
                        updated_at, last_validated_at, repository_id, expected_revision,
                    ),
                )
                if (cur.rowcount or 0) == 0:
                    raise ValueError("Repository revision conflict.")
            else:
                conn.execute(
                    """
                    UPDATE sovereign_git_repositories
                    SET repository_state = ?, current_branch = ?, head_commit = ?,
                        updated_at = ?, last_validated_at = COALESCE(?, last_validated_at)
                    WHERE repository_id = ?
                    """,
                    (
                        repository_state, current_branch, head_commit,
                        updated_at, last_validated_at, repository_id,
                    ),
                )
            conn.commit()
        rec = self.get_repository(repository_id)
        assert rec is not None
        return rec

    # ── Proposals & Operations ───────────────────────────────────────────────

    def create_proposal(self, prop: GitProposalRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_git_operation_proposals (
                    proposal_id, repository_id, operation_kind, state, safe_summary,
                    expected_head, expected_branch, expected_repo_revision,
                    payload_json, preview_json, risk_level, required_permissions_json,
                    expires_at, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    prop.proposal_id, prop.repository_id, prop.operation_kind,
                    prop.state, prop.safe_summary, prop.expected_head,
                    prop.expected_branch, prop.expected_repo_revision,
                    prop.payload_json, prop.preview_json, prop.risk_level,
                    prop.required_permissions_json, prop.expires_at, prop.revision,
                    prop.created_at, prop.updated_at,
                ),
            )
            conn.commit()

    def get_proposal(self, proposal_id: str) -> GitProposalRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_git_operation_proposals WHERE proposal_id = ?",
                (proposal_id,),
            ).fetchone()
            return self._row_to_prop(r) if r else None

    def list_proposals(self, *, repository_id: str | None = None) -> list[GitProposalRecord]:
        with self._connect() as conn:
            if repository_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_git_operation_proposals WHERE repository_id = ? ORDER BY created_at DESC LIMIT 100",
                    (repository_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_git_operation_proposals ORDER BY created_at DESC LIMIT 100"
                ).fetchall()
            return [self._row_to_prop(r) for r in rows]

    def update_proposal_state(
        self,
        proposal_id: str,
        *,
        state: str,
        expected_revision: int,
        updated_at: str,
    ) -> GitProposalRecord:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_git_operation_proposals
                SET state = ?, revision = revision + 1, updated_at = ?
                WHERE proposal_id = ? AND revision = ?
                """,
                (state, updated_at, proposal_id, expected_revision),
            )
            if (cur.rowcount or 0) == 0:
                raise ValueError("Git proposal revision conflict.")
            conn.commit()
        prop = self.get_proposal(proposal_id)
        assert prop is not None
        return prop

    def create_operation(self, op: GitOperationRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_git_operations (
                    operation_id, proposal_id, repository_id, operation_kind, state,
                    authorization_grant_id, pre_head, post_head, failure_code,
                    recovery_guidance, started_at, completed_at, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    op.operation_id, op.proposal_id, op.repository_id, op.operation_kind,
                    op.state, op.authorization_grant_id, op.pre_head, op.post_head,
                    op.failure_code, op.recovery_guidance, op.started_at,
                    op.completed_at, op.created_at,
                ),
            )
            conn.commit()

    def update_operation(self, op: GitOperationRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_git_operations
                SET state = ?, post_head = ?, failure_code = ?, recovery_guidance = ?, completed_at = ?
                WHERE operation_id = ?
                """,
                (op.state, op.post_head, op.failure_code, op.recovery_guidance, op.completed_at, op.operation_id),
            )
            conn.commit()

    def get_operation(self, operation_id: str) -> GitOperationRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_git_operations WHERE operation_id = ?",
                (operation_id,),
            ).fetchone()
            return self._row_to_op(r) if r else None

    def list_operations(self, *, repository_id: str | None = None) -> list[GitOperationRecord]:
        with self._connect() as conn:
            if repository_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_git_operations WHERE repository_id = ? ORDER BY created_at DESC LIMIT 100",
                    (repository_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_git_operations ORDER BY created_at DESC LIMIT 100"
                ).fetchall()
            return [self._row_to_op(r) for r in rows]

    # ── Locks & Recovery ─────────────────────────────────────────────────────

    def acquire_lock(self, repository_id: str, owner_operation_id: str, acquired_at: str) -> bool:
        with self._connect() as conn:
            try:
                conn.execute(
                    "INSERT INTO sovereign_git_operation_locks (repository_id, owner_operation_id, acquired_at) VALUES (?, ?, ?)",
                    (repository_id, owner_operation_id, acquired_at),
                )
                conn.commit()
                return True
            except sqlite3.IntegrityError:
                return False

    def release_lock(self, repository_id: str, owner_operation_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "DELETE FROM sovereign_git_operation_locks WHERE repository_id = ? AND owner_operation_id = ?",
                (repository_id, owner_operation_id),
            )
            conn.commit()

    def recover_interrupted_operations(self, now_iso: str) -> int:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT operation_id, repository_id FROM sovereign_git_operations WHERE state = 'running'"
            ).fetchall()
            count = 0
            for r in rows:
                conn.execute(
                    """
                    UPDATE sovereign_git_operations
                    SET state = 'interrupted', failure_code = 'backend_restarted',
                        recovery_guidance = 'Revalidate repository before starting a new proposal.',
                        completed_at = ?
                    WHERE operation_id = ?
                    """,
                    (now_iso, r["operation_id"]),
                )
                conn.execute(
                    "INSERT INTO sovereign_git_recovery_records (recovery_id, repository_id, interrupted_operation_id, guidance, created_at) VALUES (?, ?, ?, ?, ?)",
                    (f"gitrec_{uuid.uuid4().hex[:12]}", r["repository_id"], r["operation_id"], "Interrupted on restart; lock released.", now_iso),
                )
                count += 1
            conn.execute("DELETE FROM sovereign_git_operation_locks")
            conn.commit()
            return count

    @staticmethod
    def _row_to_repo(r: sqlite3.Row) -> GitRepositoryRecord:
        return GitRepositoryRecord(
            repository_id=r["repository_id"],
            workspace_root_id=r["workspace_root_id"],
            project_id=r["project_id"],
            workspace_id=r["workspace_id"],
            safe_name=r["safe_name"],
            relative_repository_root=r["relative_repository_root"],
            repository_state=r["repository_state"],
            current_branch=r["current_branch"],
            head_commit=r["head_commit"],
            git_version=r["git_version"],
            policy_version=r["policy_version"],
            revision=r["revision"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
            last_validated_at=r["last_validated_at"],
        )

    @staticmethod
    def _row_to_prop(r: sqlite3.Row) -> GitProposalRecord:
        return GitProposalRecord(
            proposal_id=r["proposal_id"],
            repository_id=r["repository_id"],
            operation_kind=r["operation_kind"],
            state=r["state"],
            safe_summary=r["safe_summary"],
            expected_head=r["expected_head"],
            expected_branch=r["expected_branch"],
            expected_repo_revision=r["expected_repo_revision"],
            payload_json=r["payload_json"],
            preview_json=r["preview_json"],
            risk_level=r["risk_level"],
            required_permissions_json=r["required_permissions_json"],
            expires_at=r["expires_at"],
            revision=r["revision"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )

    @staticmethod
    def _row_to_op(r: sqlite3.Row) -> GitOperationRecord:
        return GitOperationRecord(
            operation_id=r["operation_id"],
            proposal_id=r["proposal_id"],
            repository_id=r["repository_id"],
            operation_kind=r["operation_kind"],
            state=r["state"],
            authorization_grant_id=r["authorization_grant_id"],
            pre_head=r["pre_head"],
            post_head=r["post_head"],
            failure_code=r["failure_code"],
            recovery_guidance=r["recovery_guidance"],
            started_at=r["started_at"],
            completed_at=r["completed_at"],
            created_at=r["created_at"],
        )
