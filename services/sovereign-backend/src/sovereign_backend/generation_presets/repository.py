"""
Generation preset SQLite repository — Step 35.
Uses Step 25 connection/transaction helpers. Never logs stop sequences or sensitive content.
"""
from __future__ import annotations
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.generation_presets.models import GenerationPresetResponse

__all__ = ["GenerationPresetRepository"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_model(row) -> GenerationPresetResponse:
    try:
        stops = json.loads(row["stop_sequences_json"] or "[]")
        if not isinstance(stops, list):
            stops = []
    except Exception:
        stops = []
    return GenerationPresetResponse(
        preset_id=row["preset_id"],
        project_id=row["project_id"],
        workspace_id=row["workspace_id"],
        name=row["name"],
        description=row["description"],
        temperature=float(row["temperature"]),
        top_p=float(row["top_p"]),
        top_k=int(row["top_k"]),
        repetition_penalty=float(row["repetition_penalty"]),
        maximum_new_tokens=int(row["maximum_new_tokens"]),
        seed=row["seed"],
        stop_sequences=[str(s) for s in stops],
        status=row["status"],
        revision=row["revision"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        archived_at=row["archived_at"],
    )


class GenerationPresetRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def list_presets(
        self,
        *,
        project_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
        include_archived: bool = False,
        limit: int = 100,
    ) -> list[GenerationPresetResponse]:
        clauses: list[str] = []
        params: list[object] = []
        if project_id:
            clauses.append("project_id = ?")
            params.append(project_id)
        if workspace_id:
            clauses.append("workspace_id = ?")
            params.append(workspace_id)
        if not include_archived:
            clauses.append("status = 'active'")
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        bounded = max(1, min(limit, 200))
        params.append(bounded)
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(
                f"SELECT * FROM sovereign_generation_presets {where} "
                "ORDER BY updated_at DESC LIMIT ?",
                params,
            ).fetchall()
        return [_row_to_model(r) for r in rows]

    def get_preset(self, preset_id: str) -> Optional[GenerationPresetResponse]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_generation_presets WHERE preset_id = ?",
                (preset_id,),
            ).fetchone()
        return _row_to_model(row) if row else None

    def create_preset(
        self,
        *,
        project_id: str,
        workspace_id: Optional[str],
        name: str,
        description: Optional[str],
        temperature: float,
        top_p: float,
        top_k: int,
        repetition_penalty: float,
        maximum_new_tokens: int,
        seed: Optional[int],
        stop_sequences: list[str],
    ) -> GenerationPresetResponse:
        preset_id = str(uuid.uuid4())
        now = _now()
        stops_json = json.dumps(stop_sequences)
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                    """
                    INSERT INTO sovereign_generation_presets (
                        preset_id, project_id, workspace_id, name, description,
                        temperature, top_p, top_k, repetition_penalty, maximum_new_tokens,
                        seed, stop_sequences_json, status, revision, created_at, updated_at, archived_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', 1, ?, ?, NULL)
                    """,
                    (
                        preset_id, project_id, workspace_id, name, description,
                        temperature, top_p, top_k, repetition_penalty, maximum_new_tokens,
                        seed, stops_json, now, now,
                    ),
                )
        created = self.get_preset(preset_id)
        assert created is not None
        return created

    def update_preset(
        self,
        preset_id: str,
        expected_revision: int,
        updates: dict,
    ) -> Optional[GenerationPresetResponse]:
        now = _now()
        clean: dict[str, object] = {}
        direct_fields = (
            "workspace_id", "name", "description", "temperature", "top_p",
            "top_k", "repetition_penalty", "maximum_new_tokens", "seed",
        )
        for field in direct_fields:
            if field in updates:
                clean[field] = updates[field]
        if updates.get("clear_seed"):
            clean["seed"] = None
        if "stop_sequences" in updates and updates["stop_sequences"] is not None:
            clean["stop_sequences_json"] = json.dumps(updates["stop_sequences"])

        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision, status FROM sovereign_generation_presets WHERE preset_id = ?",
                (preset_id,),
            ).fetchone()
            if row is None:
                return None
            if row["revision"] != expected_revision:
                raise ValueError(
                    f"Revision conflict: expected {expected_revision}, got {row['revision']}"
                )
            if row["status"] == "archived":
                raise ValueError("Cannot edit an archived generation preset")
            if clean:
                set_clauses = ", ".join(f"{k} = ?" for k in clean)
                vals = list(clean.values()) + [now, preset_id, expected_revision]
                cur = conn.execute(
                    f"UPDATE sovereign_generation_presets "
                    f"SET {set_clauses}, revision = revision + 1, updated_at = ? "
                    f"WHERE preset_id = ? AND revision = ?",
                    vals,
                )
            else:
                cur = conn.execute(
                    "UPDATE sovereign_generation_presets "
                    "SET revision = revision + 1, updated_at = ? "
                    "WHERE preset_id = ? AND revision = ?",
                    (now, preset_id, expected_revision),
                )
            if cur.rowcount == 0:
                raise ValueError("Revision conflict")
        return self.get_preset(preset_id)

    def set_status(
        self,
        preset_id: str,
        expected_revision: int,
        target_status: str,
    ) -> Optional[GenerationPresetResponse]:
        now = _now()
        archived_at = now if target_status == "archived" else None
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision FROM sovereign_generation_presets WHERE preset_id = ?",
                (preset_id,),
            ).fetchone()
            if row is None:
                return None
            if row["revision"] != expected_revision:
                raise ValueError(
                    f"Revision conflict: expected {expected_revision}, got {row['revision']}"
                )
            cur = conn.execute(
                """
                UPDATE sovereign_generation_presets
                SET status = ?, archived_at = ?, revision = revision + 1, updated_at = ?
                WHERE preset_id = ? AND revision = ?
                """,
                (target_status, archived_at, now, preset_id, expected_revision),
            )
            if cur.rowcount == 0:
                raise ValueError("Revision conflict")
        return self.get_preset(preset_id)
