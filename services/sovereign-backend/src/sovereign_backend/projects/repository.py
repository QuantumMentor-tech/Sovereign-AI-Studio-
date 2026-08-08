"""
Project repository — Step 27.
Uses Step 25 connection/transaction architecture. No raw SQL in routes.
"""
from __future__ import annotations
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.projects.models import ProjectRecord

__all__ = ["ProjectRepository"]

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_record(row: object) -> ProjectRecord:
    return ProjectRecord(
        project_id=row["project_id"],  # type: ignore[index]
        name=row["name"],  # type: ignore[index]
        description=row["description"],  # type: ignore[index]
        status=row["status"],  # type: ignore[index]
        revision=row["revision"],  # type: ignore[index]
        created_at=row["created_at"],  # type: ignore[index]
        updated_at=row["updated_at"],  # type: ignore[index]
        archived_at=row["archived_at"],  # type: ignore[index]
    )


class ProjectRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def get(self, project_id: str) -> ProjectRecord | None:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_projects WHERE project_id = ?",
                (project_id,),
            ).fetchone()
        return _row_to_record(row) if row else None

    def get_by_name(self, name: str, exclude_id: str | None = None) -> ProjectRecord | None:
        """Find active project by name (case-insensitive)."""
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            if exclude_id:
                row = conn.execute(
                    "SELECT * FROM sovereign_projects WHERE lower(name)=lower(?) AND status='active' AND project_id != ?",
                    (name, exclude_id),
                ).fetchone()
            else:
                row = conn.execute(
                    "SELECT * FROM sovereign_projects WHERE lower(name)=lower(?) AND status='active'",
                    (name,),
                ).fetchone()
        return _row_to_record(row) if row else None

    def list_projects(
        self,
        status: str | None = None,
        query: str | None = None,
        limit: int = 50,
    ) -> list[ProjectRecord]:
        limit = min(limit, 100)
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            if status and query:
                rows = conn.execute(
                    "SELECT * FROM sovereign_projects WHERE status=? AND lower(name) LIKE lower(?) "
                    "ORDER BY updated_at DESC LIMIT ?",
                    (status, f"%{query}%", limit),
                ).fetchall()
            elif status:
                rows = conn.execute(
                    "SELECT * FROM sovereign_projects WHERE status=? ORDER BY updated_at DESC LIMIT ?",
                    (status, limit),
                ).fetchall()
            elif query:
                rows = conn.execute(
                    "SELECT * FROM sovereign_projects WHERE lower(name) LIKE lower(?) "
                    "ORDER BY updated_at DESC LIMIT ?",
                    (f"%{query}%", limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_projects ORDER BY updated_at DESC LIMIT ?",
                    (limit,),
                ).fetchall()
        return [_row_to_record(r) for r in rows]

    def create(self, name: str, description: str | None) -> ProjectRecord:
        now = _now()
        project_id = str(uuid.uuid4())
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "INSERT INTO sovereign_projects "
                "(project_id, name, description, status, revision, created_at, updated_at, archived_at) "
                "VALUES (?, ?, ?, 'active', 1, ?, ?, NULL)",
                (project_id, name, description, now, now),
            )
        return self.get(project_id)  # type: ignore[return-value]

    def update(
        self,
        project_id: str,
        name: str | None,
        description: str | None,
        expected_revision: int,
    ) -> ProjectRecord | None:
        """Update project. Returns None on revision conflict."""
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision, name FROM sovereign_projects WHERE project_id=?",
                (project_id,),
            ).fetchone()
            if row is None:
                return None
            if row["revision"] != expected_revision:
                return None
            new_name = name if name is not None else row["name"]
            new_rev = expected_revision + 1
            conn.execute(
                "UPDATE sovereign_projects SET name=?, description=?, revision=?, updated_at=? "
                "WHERE project_id=? AND revision=?",
                (new_name, description, new_rev, now, project_id, expected_revision),
            )
        return self.get(project_id)

    def archive(self, project_id: str, expected_revision: int) -> ProjectRecord | None:
        """Archive project. Returns None on conflict. Caller archives workspaces in same transaction."""
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision, status FROM sovereign_projects WHERE project_id=?",
                (project_id,),
            ).fetchone()
            if row is None:
                return None
            if row["revision"] != expected_revision:
                return None
            if row["status"] == "archived":
                return None
            new_rev = expected_revision + 1
            conn.execute(
                "UPDATE sovereign_projects SET status='archived', archived_at=?, revision=?, updated_at=? "
                "WHERE project_id=? AND revision=?",
                (now, new_rev, now, project_id, expected_revision),
            )
            # Archive all active workspaces in same transaction
            conn.execute(
                "UPDATE sovereign_workspaces SET status='archived', archived_at=?, revision=revision+1, updated_at=? "
                "WHERE project_id=? AND status='active'",
                (now, now, project_id),
            )
        return self.get(project_id)

    def restore(self, project_id: str, expected_revision: int) -> ProjectRecord | None:
        """Restore project to active. Does NOT auto-restore workspaces."""
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision, status FROM sovereign_projects WHERE project_id=?",
                (project_id,),
            ).fetchone()
            if row is None:
                return None
            if row["revision"] != expected_revision:
                return None
            if row["status"] == "active":
                return None
            new_rev = expected_revision + 1
            conn.execute(
                "UPDATE sovereign_projects SET status='active', archived_at=NULL, revision=?, updated_at=? "
                "WHERE project_id=? AND revision=?",
                (new_rev, now, project_id, expected_revision),
            )
        return self.get(project_id)

    def count_active(self) -> int:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT COUNT(*) as n FROM sovereign_projects WHERE status='active'"
            ).fetchone()
        return row["n"] if row else 0
