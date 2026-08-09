"""Artifact registry repository — Step 28."""
from __future__ import annotations
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.registry.artifacts.models import ArtifactRecord

__all__ = ["ArtifactRepository"]
logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_record(row: object) -> ArtifactRecord:
    return ArtifactRecord(
        artifact_id=row["artifact_id"],  # type: ignore[index]
        project_id=row["project_id"],  # type: ignore[index]
        workspace_id=row["workspace_id"],  # type: ignore[index]
        name=row["name"],  # type: ignore[index]
        description=row["description"],  # type: ignore[index]
        artifact_type=row["artifact_type"],  # type: ignore[index]
        media_type=row["media_type"],  # type: ignore[index]
        source_mode=row["source_mode"],  # type: ignore[index]
        source_path=row["source_path"],  # type: ignore[index]
        source_name=row["source_name"],  # type: ignore[index]
        size_bytes=row["size_bytes"],  # type: ignore[index]
        availability_state=row["availability_state"],  # type: ignore[index]
        status=row["status"],  # type: ignore[index]
        revision=row["revision"],  # type: ignore[index]
        created_at=row["created_at"],  # type: ignore[index]
        updated_at=row["updated_at"],  # type: ignore[index]
        archived_at=row["archived_at"],  # type: ignore[index]
    )


class ArtifactRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def get(self, artifact_id: str) -> ArtifactRecord | None:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute("SELECT * FROM sovereign_artifacts WHERE artifact_id=?", (artifact_id,)).fetchone()
        return _row_to_record(row) if row else None

    def list_by_project(self, project_id: str, status: str | None = None, query: str | None = None, limit: int = 50) -> list[ArtifactRecord]:
        limit = min(limit, 100)
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            if status and query:
                rows = conn.execute("SELECT * FROM sovereign_artifacts WHERE project_id=? AND status=? AND lower(name) LIKE lower(?) ORDER BY updated_at DESC LIMIT ?", (project_id, status, f"%{query}%", limit)).fetchall()
            elif status:
                rows = conn.execute("SELECT * FROM sovereign_artifacts WHERE project_id=? AND status=? ORDER BY updated_at DESC LIMIT ?", (project_id, status, limit)).fetchall()
            elif query:
                rows = conn.execute("SELECT * FROM sovereign_artifacts WHERE project_id=? AND lower(name) LIKE lower(?) ORDER BY updated_at DESC LIMIT ?", (project_id, f"%{query}%", limit)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM sovereign_artifacts WHERE project_id=? ORDER BY updated_at DESC LIMIT ?", (project_id, limit)).fetchall()
        return [_row_to_record(r) for r in rows]

    def create(self, project_id: str, workspace_id: str | None, name: str, description: str | None,
               artifact_type: str, media_type: str | None, source_mode: str,
               source_path: str | None, source_name: str | None, size_bytes: int | None,
               availability_state: str) -> ArtifactRecord:
        now = _now()
        artifact_id = str(uuid.uuid4())
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "INSERT INTO sovereign_artifacts "
                "(artifact_id,project_id,workspace_id,name,description,artifact_type,media_type,"
                "source_mode,source_path,source_name,size_bytes,availability_state,status,revision,created_at,updated_at,archived_at) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,'active',1,?,?,NULL)",
                (artifact_id, project_id, workspace_id, name, description, artifact_type, media_type,
                 source_mode, source_path, source_name, size_bytes, availability_state, now, now),
            )
        return self.get(artifact_id)  # type: ignore[return-value]

    def update(self, artifact_id: str, name: str | None, description: str | None, media_type: str | None,
               source_path: str | None, source_name: str | None, size_bytes: int | None,
               availability_state: str | None, expected_revision: int) -> ArtifactRecord | None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute("SELECT * FROM sovereign_artifacts WHERE artifact_id=?", (artifact_id,)).fetchone()
            if row is None or row["revision"] != expected_revision:
                return None
            conn.execute(
                "UPDATE sovereign_artifacts SET name=?,description=?,media_type=?,source_path=?,source_name=?,size_bytes=?,availability_state=?,revision=?,updated_at=? WHERE artifact_id=? AND revision=?",
                (name or row["name"], description if description is not None else row["description"],
                 media_type if media_type is not None else row["media_type"],
                 source_path if source_path is not None else row["source_path"],
                 source_name if source_name is not None else row["source_name"],
                 size_bytes if size_bytes is not None else row["size_bytes"],
                 availability_state if availability_state is not None else row["availability_state"],
                 expected_revision + 1, now, artifact_id, expected_revision),
            )
        return self.get(artifact_id)

    def archive(self, artifact_id: str, expected_revision: int) -> ArtifactRecord | None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute("SELECT revision, status FROM sovereign_artifacts WHERE artifact_id=?", (artifact_id,)).fetchone()
            if row is None or row["revision"] != expected_revision or row["status"] == "archived":
                return None
            conn.execute("UPDATE sovereign_artifacts SET status='archived',archived_at=?,revision=?,updated_at=? WHERE artifact_id=? AND revision=?", (now, expected_revision + 1, now, artifact_id, expected_revision))
        return self.get(artifact_id)

    def restore(self, artifact_id: str, expected_revision: int) -> ArtifactRecord | None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute("SELECT revision, status FROM sovereign_artifacts WHERE artifact_id=?", (artifact_id,)).fetchone()
            if row is None or row["revision"] != expected_revision or row["status"] == "active":
                return None
            conn.execute("UPDATE sovereign_artifacts SET status='active',archived_at=NULL,revision=?,updated_at=? WHERE artifact_id=? AND revision=?", (expected_revision + 1, now, artifact_id, expected_revision))
        return self.get(artifact_id)

    def update_availability(self, artifact_id: str, availability_state: str, source_name: str | None, size_bytes: int | None, revision: int) -> ArtifactRecord | None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute("SELECT availability_state,source_name,size_bytes FROM sovereign_artifacts WHERE artifact_id=?", (artifact_id,)).fetchone()
            if row is None:
                return None
            changed = row["availability_state"] != availability_state or row["source_name"] != source_name or row["size_bytes"] != size_bytes
            conn.execute("UPDATE sovereign_artifacts SET availability_state=?,source_name=?,size_bytes=?,revision=?,updated_at=? WHERE artifact_id=?",
                         (availability_state, source_name, size_bytes, revision + 1 if changed else revision, now, artifact_id))
        return self.get(artifact_id)

    def count_active(self, project_id: str | None = None) -> int:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            if project_id:
                row = conn.execute("SELECT COUNT(*) as n FROM sovereign_artifacts WHERE status='active' AND project_id=?", (project_id,)).fetchone()
            else:
                row = conn.execute("SELECT COUNT(*) as n FROM sovereign_artifacts WHERE status='active'").fetchone()
        return row["n"] if row else 0
