"""Model registry repository — Step 28. Uses Step 25 connection architecture."""
from __future__ import annotations
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.registry.models.models import ModelRecord

__all__ = ["ModelRepository"]
logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_record(row: object) -> ModelRecord:
    return ModelRecord(
        model_id=row["model_id"],  # type: ignore[index]
        project_id=row["project_id"],  # type: ignore[index]
        workspace_id=row["workspace_id"],  # type: ignore[index]
        name=row["name"],  # type: ignore[index]
        description=row["description"],  # type: ignore[index]
        model_family=row["model_family"],  # type: ignore[index]
        model_format=row["model_format"],  # type: ignore[index]
        parameter_count=row["parameter_count"],  # type: ignore[index]
        quantization=row["quantization"],  # type: ignore[index]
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


class ModelRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def get(self, model_id: str) -> ModelRecord | None:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute("SELECT * FROM sovereign_models WHERE model_id=?", (model_id,)).fetchone()
        return _row_to_record(row) if row else None

    def list_by_project(
        self, project_id: str,
        status: str | None = None,
        query: str | None = None,
        limit: int = 50,
    ) -> list[ModelRecord]:
        limit = min(limit, 100)
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            if status and query:
                rows = conn.execute(
                    "SELECT * FROM sovereign_models WHERE project_id=? AND status=? AND lower(name) LIKE lower(?) "
                    "ORDER BY updated_at DESC LIMIT ?",
                    (project_id, status, f"%{query}%", limit),
                ).fetchall()
            elif status:
                rows = conn.execute(
                    "SELECT * FROM sovereign_models WHERE project_id=? AND status=? ORDER BY updated_at DESC LIMIT ?",
                    (project_id, status, limit),
                ).fetchall()
            elif query:
                rows = conn.execute(
                    "SELECT * FROM sovereign_models WHERE project_id=? AND lower(name) LIKE lower(?) "
                    "ORDER BY updated_at DESC LIMIT ?",
                    (project_id, f"%{query}%", limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_models WHERE project_id=? ORDER BY updated_at DESC LIMIT ?",
                    (project_id, limit),
                ).fetchall()
        return [_row_to_record(r) for r in rows]

    def create(
        self, project_id: str, workspace_id: str | None,
        name: str, description: str | None,
        model_family: str | None, model_format: str,
        parameter_count: int | None, quantization: str | None,
        source_mode: str, source_path: str | None,
        source_name: str | None, size_bytes: int | None,
        availability_state: str,
    ) -> ModelRecord:
        now = _now()
        model_id = str(uuid.uuid4())
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "INSERT INTO sovereign_models "
                "(model_id, project_id, workspace_id, name, description, model_family, model_format, "
                "parameter_count, quantization, source_mode, source_path, source_name, size_bytes, "
                "availability_state, status, revision, created_at, updated_at, archived_at) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,'active',1,?,?,NULL)",
                (model_id, project_id, workspace_id, name, description,
                 model_family, model_format, parameter_count, quantization,
                 source_mode, source_path, source_name, size_bytes,
                 availability_state, now, now),
            )
        return self.get(model_id)  # type: ignore[return-value]

    def update(
        self, model_id: str,
        name: str | None, description: str | None,
        model_family: str | None, parameter_count: int | None,
        quantization: str | None, source_path: str | None,
        source_name: str | None, size_bytes: int | None,
        availability_state: str | None,
        expected_revision: int,
    ) -> ModelRecord | None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision, name, description, model_family, parameter_count, quantization, "
                "source_path, source_name, size_bytes, availability_state "
                "FROM sovereign_models WHERE model_id=?",
                (model_id,),
            ).fetchone()
            if row is None or row["revision"] != expected_revision:
                return None
            new_name = name if name is not None else row["name"]
            new_desc = description if description is not None else row["description"]
            new_family = model_family if model_family is not None else row["model_family"]
            new_pc = parameter_count if parameter_count is not None else row["parameter_count"]
            new_quant = quantization if quantization is not None else row["quantization"]
            new_sp = source_path if source_path is not None else row["source_path"]
            new_sn = source_name if source_name is not None else row["source_name"]
            new_sb = size_bytes if size_bytes is not None else row["size_bytes"]
            new_avail = availability_state if availability_state is not None else row["availability_state"]
            conn.execute(
                "UPDATE sovereign_models SET name=?,description=?,model_family=?,parameter_count=?,"
                "quantization=?,source_path=?,source_name=?,size_bytes=?,availability_state=?,"
                "revision=?,updated_at=? WHERE model_id=? AND revision=?",
                (new_name, new_desc, new_family, new_pc, new_quant,
                 new_sp, new_sn, new_sb, new_avail,
                 expected_revision + 1, now, model_id, expected_revision),
            )
        return self.get(model_id)

    def archive(self, model_id: str, expected_revision: int) -> ModelRecord | None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision, status FROM sovereign_models WHERE model_id=?", (model_id,)
            ).fetchone()
            if row is None or row["revision"] != expected_revision or row["status"] == "archived":
                return None
            conn.execute(
                "UPDATE sovereign_models SET status='archived', archived_at=?, revision=?, updated_at=? "
                "WHERE model_id=? AND revision=?",
                (now, expected_revision + 1, now, model_id, expected_revision),
            )
        return self.get(model_id)

    def restore(self, model_id: str, expected_revision: int) -> ModelRecord | None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision, status FROM sovereign_models WHERE model_id=?", (model_id,)
            ).fetchone()
            if row is None or row["revision"] != expected_revision or row["status"] == "active":
                return None
            conn.execute(
                "UPDATE sovereign_models SET status='active', archived_at=NULL, revision=?, updated_at=? "
                "WHERE model_id=? AND revision=?",
                (expected_revision + 1, now, model_id, expected_revision),
            )
        return self.get(model_id)

    def update_availability(
        self, model_id: str,
        availability_state: str,
        source_name: str | None,
        size_bytes: int | None,
        revision: int,
    ) -> ModelRecord | None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT availability_state, source_name, size_bytes FROM sovereign_models WHERE model_id=?",
                (model_id,),
            ).fetchone()
            if row is None:
                return None
            # Only bump revision if something public changed
            changed = (
                row["availability_state"] != availability_state or
                row["source_name"] != source_name or
                row["size_bytes"] != size_bytes
            )
            new_rev = revision + 1 if changed else revision
            conn.execute(
                "UPDATE sovereign_models SET availability_state=?,source_name=?,size_bytes=?,revision=?,updated_at=? "
                "WHERE model_id=?",
                (availability_state, source_name, size_bytes, new_rev, now, model_id),
            )
        return self.get(model_id)

    def count_active(self, project_id: str | None = None) -> int:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            if project_id:
                row = conn.execute(
                    "SELECT COUNT(*) as n FROM sovereign_models WHERE status='active' AND project_id=?",
                    (project_id,),
                ).fetchone()
            else:
                row = conn.execute("SELECT COUNT(*) as n FROM sovereign_models WHERE status='active'").fetchone()
        return row["n"] if row else 0
