"""
Prompt template SQLite repository — Step 35.
Uses Step 25 connection/transaction helpers. Never logs content fields.
"""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.prompts.models import PromptTemplateResponse

__all__ = ["PromptTemplateRepository"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_model(row) -> PromptTemplateResponse:
    return PromptTemplateResponse(
        template_id=row["template_id"],
        project_id=row["project_id"],
        workspace_id=row["workspace_id"],
        name=row["name"],
        description=row["description"],
        template_kind=row["template_kind"],
        content=row["content"],
        status=row["status"],
        revision=row["revision"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        archived_at=row["archived_at"],
    )


class PromptTemplateRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def list_templates(
        self,
        *,
        project_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
        template_kind: Optional[str] = None,
        include_archived: bool = False,
        limit: int = 100,
    ) -> list[PromptTemplateResponse]:
        clauses: list[str] = []
        params: list[object] = []
        if project_id:
            clauses.append("project_id = ?")
            params.append(project_id)
        if workspace_id:
            clauses.append("workspace_id = ?")
            params.append(workspace_id)
        if template_kind:
            clauses.append("template_kind = ?")
            params.append(template_kind)
        if not include_archived:
            clauses.append("status = 'active'")
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        bounded = max(1, min(limit, 200))
        params.append(bounded)
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(
                f"SELECT * FROM sovereign_prompt_templates {where} "
                "ORDER BY updated_at DESC LIMIT ?",
                params,
            ).fetchall()
        return [_row_to_model(r) for r in rows]

    def get_template(self, template_id: str) -> Optional[PromptTemplateResponse]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_prompt_templates WHERE template_id = ?",
                (template_id,),
            ).fetchone()
        return _row_to_model(row) if row else None

    def create_template(
        self,
        *,
        project_id: str,
        workspace_id: Optional[str],
        name: str,
        description: Optional[str],
        template_kind: str,
        content: str,
    ) -> PromptTemplateResponse:
        template_id = str(uuid.uuid4())
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                    """
                    INSERT INTO sovereign_prompt_templates (
                        template_id, project_id, workspace_id, name, description,
                        template_kind, content, status, revision, created_at, updated_at, archived_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, 'active', 1, ?, ?, NULL)
                    """,
                    (template_id, project_id, workspace_id, name, description, template_kind, content, now, now),
                )
        created = self.get_template(template_id)
        assert created is not None
        return created

    def update_template(
        self,
        template_id: str,
        expected_revision: int,
        updates: dict,
    ) -> Optional[PromptTemplateResponse]:
        now = _now()
        allowed = {"workspace_id", "name", "description", "template_kind", "content"}
        clean = {k: v for k, v in updates.items() if k in allowed}
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision, status FROM sovereign_prompt_templates WHERE template_id = ?",
                (template_id,),
            ).fetchone()
            if row is None:
                return None
            if row["revision"] != expected_revision:
                raise ValueError(
                    f"Revision conflict: expected {expected_revision}, got {row['revision']}"
                )
            if row["status"] == "archived":
                raise ValueError("Cannot edit an archived prompt template")
            if clean:
                set_clauses = ", ".join(f"{k} = ?" for k in clean)
                vals = list(clean.values()) + [now, template_id, expected_revision]
                cur = conn.execute(
                    f"UPDATE sovereign_prompt_templates "
                    f"SET {set_clauses}, revision = revision + 1, updated_at = ? "
                    f"WHERE template_id = ? AND revision = ?",
                    vals,
                )
            else:
                cur = conn.execute(
                    "UPDATE sovereign_prompt_templates "
                    "SET revision = revision + 1, updated_at = ? "
                    "WHERE template_id = ? AND revision = ?",
                    (now, template_id, expected_revision),
                )
            if cur.rowcount == 0:
                raise ValueError("Revision conflict")
        return self.get_template(template_id)

    def set_status(
        self,
        template_id: str,
        expected_revision: int,
        target_status: str,
    ) -> Optional[PromptTemplateResponse]:
        now = _now()
        archived_at = now if target_status == "archived" else None
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT revision, status FROM sovereign_prompt_templates WHERE template_id = ?",
                (template_id,),
            ).fetchone()
            if row is None:
                return None
            if row["revision"] != expected_revision:
                raise ValueError(
                    f"Revision conflict: expected {expected_revision}, got {row['revision']}"
                )
            cur = conn.execute(
                """
                UPDATE sovereign_prompt_templates
                SET status = ?, archived_at = ?, revision = revision + 1, updated_at = ?
                WHERE template_id = ? AND revision = ?
                """,
                (target_status, archived_at, now, template_id, expected_revision),
            )
            if cur.rowcount == 0:
                raise ValueError("Revision conflict")
        return self.get_template(template_id)
