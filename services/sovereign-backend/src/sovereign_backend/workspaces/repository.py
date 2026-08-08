"""
Workspace and selection repository — Step 27.
Uses Step 25 connection/transaction architecture.
"""
from __future__ import annotations
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.workspaces.models import (
    WorkspaceRecord, SelectionRecord, SELECTION_ID,
)

__all__ = ["WorkspaceRepository"]
logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_workspace(row: object) -> WorkspaceRecord:
    return WorkspaceRecord(
        workspace_id=row["workspace_id"],  # type: ignore[index]
        project_id=row["project_id"],  # type: ignore[index]
        name=row["name"],  # type: ignore[index]
        description=row["description"],  # type: ignore[index]
        workspace_type=row["workspace_type"],  # type: ignore[index]
        status=row["status"],  # type: ignore[index]
        revision=row["revision"],  # type: ignore[index]
        created_at=row["created_at"],  # type: ignore[index]
        updated_at=row["updated_at"],  # type: ignore[index]
        archived_at=row["archived_at"],  # type: ignore[index]
    )


def _row_to_selection(row: object) -> SelectionRecord:
    return SelectionRecord(
        selection_id=row["selection_id"],  # type: ignore[index]
        active_project_id=row["active_project_id"],  # type: ignore[index]
        active_workspace_id=row["active_workspace_id"],  # type: ignore[index]
        revision=row["revision"],  # type: ignore[index]
        updated_at=row["updated_at"],  # type: ignore[index]
    )


class WorkspaceRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    # ── Workspace CRUD ──────────────────────────────────────────────────────

    def get(self, workspace_id: str) -> WorkspaceRecord | None:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_workspaces WHERE workspace_id=?",
                (workspace_id,),
            ).fetchone()
        return _row_to_workspace(row) if row else None

    def get_by_name_in_project(self, project_id: str, name: str, exclude_id: str | None = None) -> WorkspaceRecord | None:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            if exclude_id:
                row = conn.execute(
                    "SELECT * FROM sovereign_workspaces WHERE project_id=? AND lower(name)=lower(?) "
                    "AND status='active' AND workspace_id != ?",
                    (project_id, name, exclude_id),
                ).fetchone()
            else:
                row = conn.execute(
                    "SELECT * FROM sovereign_workspaces WHERE project_id=? AND lower(name)=lower(?) AND status='active'",
                    (project_id, name),
                ).fetchone()
        return _row_to_workspace(row) if row else None

    def list_by_project(
        self,
        project_id: str,
        status: str | None = None,
        query: str | None = None,
        limit: int = 50,
    ) -> list[WorkspaceRecord]:
        limit = min(limit, 100)
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            if status and query:
                rows = conn.execute(
                    "SELECT * FROM sovereign_workspaces WHERE project_id=? AND status=? AND lower(name) LIKE lower(?) "
                    "ORDER BY updated_at DESC LIMIT ?",
                    (project_id, status, f"%{query}%", limit),
                ).fetchall()
            elif status:
                rows = conn.execute(
                    "SELECT * FROM sovereign_workspaces WHERE project_id=? AND status=? "
                    "ORDER BY updated_at DESC LIMIT ?",
                    (project_id, status, limit),
                ).fetchall()
            elif query:
                rows = conn.execute(
                    "SELECT * FROM sovereign_workspaces WHERE project_id=? AND lower(name) LIKE lower(?) "
                    "ORDER BY updated_at DESC LIMIT ?",
                    (project_id, f"%{query}%", limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_workspaces WHERE project_id=? ORDER BY updated_at DESC LIMIT ?",
                    (project_id, limit),
                ).fetchall()
        return [_row_to_workspace(r) for r in rows]

    def create(
        self, project_id: str, name: str, description: str | None, workspace_type: str
    ) -> WorkspaceRecord:
        now = _now()
        workspace_id = str(uuid.uuid4())
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "INSERT INTO sovereign_workspaces "
                "(workspace_id, project_id, name, description, workspace_type, status, revision, "
                "created_at, updated_at, archived_at) "
                "VALUES (?, ?, ?, ?, ?, 'active', 1, ?, ?, NULL)",
                (workspace_id, project_id, name, description, workspace_type, now, now),
            )
        return self.get(workspace_id)  # type: ignore[return-value]

    def update(
        self,
        workspace_id: str,
        name: str | None,
        description: str | None,
        expected_revision: int,
    ) -> WorkspaceRecord | None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision, name FROM sovereign_workspaces WHERE workspace_id=?",
                (workspace_id,),
            ).fetchone()
            if row is None or row["revision"] != expected_revision:
                return None
            new_name = name if name is not None else row["name"]
            new_rev = expected_revision + 1
            conn.execute(
                "UPDATE sovereign_workspaces SET name=?, description=?, revision=?, updated_at=? "
                "WHERE workspace_id=? AND revision=?",
                (new_name, description, new_rev, now, workspace_id, expected_revision),
            )
        return self.get(workspace_id)

    def archive(self, workspace_id: str, expected_revision: int) -> WorkspaceRecord | None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision, status FROM sovereign_workspaces WHERE workspace_id=?",
                (workspace_id,),
            ).fetchone()
            if row is None or row["revision"] != expected_revision or row["status"] == "archived":
                return None
            new_rev = expected_revision + 1
            conn.execute(
                "UPDATE sovereign_workspaces SET status='archived', archived_at=?, revision=?, updated_at=? "
                "WHERE workspace_id=? AND revision=?",
                (now, new_rev, now, workspace_id, expected_revision),
            )
        return self.get(workspace_id)

    def restore(self, workspace_id: str, expected_revision: int) -> WorkspaceRecord | None:
        """Restore workspace. Parent project must be active."""
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT w.revision, w.status, w.project_id, p.status as project_status "
                "FROM sovereign_workspaces w "
                "JOIN sovereign_projects p ON w.project_id = p.project_id "
                "WHERE w.workspace_id=?",
                (workspace_id,),
            ).fetchone()
            if row is None or row["revision"] != expected_revision:
                return None
            if row["status"] == "active":
                return None
            if row["project_status"] != "active":
                return None  # Cannot restore if parent project is archived
            new_rev = expected_revision + 1
            conn.execute(
                "UPDATE sovereign_workspaces SET status='active', archived_at=NULL, revision=?, updated_at=? "
                "WHERE workspace_id=? AND revision=?",
                (new_rev, now, workspace_id, expected_revision),
            )
        return self.get(workspace_id)

    def count_active(self, project_id: str | None = None) -> int:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            if project_id:
                row = conn.execute(
                    "SELECT COUNT(*) as n FROM sovereign_workspaces WHERE status='active' AND project_id=?",
                    (project_id,),
                ).fetchone()
            else:
                row = conn.execute(
                    "SELECT COUNT(*) as n FROM sovereign_workspaces WHERE status='active'"
                ).fetchone()
        return row["n"] if row else 0

    # ── Selection ───────────────────────────────────────────────────────────

    def get_selection(self) -> SelectionRecord:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_workspace_selection WHERE selection_id=?",
                (SELECTION_ID,),
            ).fetchone()
        if row is None:
            # Return default without writing — write happens lazily on first set_selection
            from dataclasses import dataclass
            return SelectionRecord(
                selection_id=SELECTION_ID,
                active_project_id=None,
                active_workspace_id=None,
                revision=1,
                updated_at=_now(),
            )
        return _row_to_selection(row)

    def set_selection(
        self,
        active_project_id: str | None,
        active_workspace_id: str | None,
        expected_revision: int,
    ) -> SelectionRecord | None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_workspace_selection WHERE selection_id=?",
                (SELECTION_ID,),
            ).fetchone()
            if row is None:
                new_rev = 2
                conn.execute(
                    "INSERT INTO sovereign_workspace_selection "
                    "(selection_id, active_project_id, active_workspace_id, revision, updated_at) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (SELECTION_ID, active_project_id, active_workspace_id, new_rev, now),
                )
            else:
                if row["revision"] != expected_revision:
                    return None
                new_rev = expected_revision + 1
                conn.execute(
                    "UPDATE sovereign_workspace_selection SET "
                    "active_project_id=?, active_workspace_id=?, revision=?, updated_at=? "
                    "WHERE selection_id=? AND revision=?",
                    (active_project_id, active_workspace_id, new_rev, now, SELECTION_ID, expected_revision),
                )
            # Read back within same transaction before commit
            final_row = conn.execute(
                "SELECT * FROM sovereign_workspace_selection WHERE selection_id=?",
                (SELECTION_ID,),
            ).fetchone()
        return _row_to_selection(final_row) if final_row else None

    def clear_selection_for_project(self, project_id: str) -> None:
        """Clear selection if it references the given project (used during archive)."""
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_workspace_selection WHERE selection_id=? AND active_project_id=?",
                (SELECTION_ID, project_id),
            ).fetchone()
            if row is not None:
                conn.execute(
                    "UPDATE sovereign_workspace_selection SET "
                    "active_project_id=NULL, active_workspace_id=NULL, revision=revision+1, updated_at=? "
                    "WHERE selection_id=?",
                    (now, SELECTION_ID),
                )

    def clear_selection_for_workspace(self, workspace_id: str) -> None:
        """Clear selection if it references the given workspace."""
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_workspace_selection WHERE selection_id=? AND active_workspace_id=?",
                (SELECTION_ID, workspace_id),
            ).fetchone()
            if row is not None:
                conn.execute(
                    "UPDATE sovereign_workspace_selection SET "
                    "active_workspace_id=NULL, revision=revision+1, updated_at=? "
                    "WHERE selection_id=?",
                    (now, SELECTION_ID),
                )
