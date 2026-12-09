"""
Prompt template service — Step 35.
Enforces project/workspace ownership and template validation.
"""
from __future__ import annotations
from pathlib import Path
from typing import Optional

from sovereign_backend.database.connection import open_connection
from sovereign_backend.prompts.models import (
    PromptTemplateCreate,
    PromptTemplateListResponse,
    PromptTemplateResponse,
    PromptTemplateUpdate,
)
from sovereign_backend.prompts.repository import PromptTemplateRepository

__all__ = ["PromptTemplateService"]


class PromptTemplateService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms
        self._repo = PromptTemplateRepository(db_path, busy_timeout_ms)

    def _validate_ownership(self, project_id: str, workspace_id: Optional[str]) -> None:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            proj = conn.execute(
                "SELECT project_id, status FROM sovereign_projects WHERE project_id = ?",
                (project_id,),
            ).fetchone()
            if proj is None:
                raise ValueError(f"Project not found: {project_id}")
            if workspace_id is not None:
                ws = conn.execute(
                    "SELECT workspace_id, project_id FROM sovereign_workspaces WHERE workspace_id = ?",
                    (workspace_id,),
                ).fetchone()
                if ws is None:
                    raise ValueError(f"Workspace not found: {workspace_id}")
                if ws["project_id"] != project_id:
                    raise ValueError("Workspace does not belong to project")

    def list_templates(
        self,
        *,
        project_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
        template_kind: Optional[str] = None,
        include_archived: bool = False,
        limit: int = 100,
    ) -> PromptTemplateListResponse:
        items = self._repo.list_templates(
            project_id=project_id,
            workspace_id=workspace_id,
            template_kind=template_kind,
            include_archived=include_archived,
            limit=limit,
        )
        return PromptTemplateListResponse(templates=items, total=len(items))

    def get_template(self, template_id: str) -> Optional[PromptTemplateResponse]:
        return self._repo.get_template(template_id)

    def create_template(self, req: PromptTemplateCreate) -> PromptTemplateResponse:
        self._validate_ownership(req.project_id, req.workspace_id)
        return self._repo.create_template(
            project_id=req.project_id,
            workspace_id=req.workspace_id,
            name=req.name,
            description=req.description,
            template_kind=req.template_kind,
            content=req.content,
        )

    def update_template(self, template_id: str, req: PromptTemplateUpdate) -> Optional[PromptTemplateResponse]:
        existing = self._repo.get_template(template_id)
        if existing is None:
            return None
        updates = req.model_dump(exclude={"expected_revision"}, exclude_none=True)
        if "workspace_id" in updates:
            self._validate_ownership(existing.project_id, updates["workspace_id"])
        return self._repo.update_template(template_id, req.expected_revision, updates)

    def archive_template(self, template_id: str, expected_revision: int) -> Optional[PromptTemplateResponse]:
        return self._repo.set_status(template_id, expected_revision, "archived")

    def restore_template(self, template_id: str, expected_revision: int) -> Optional[PromptTemplateResponse]:
        return self._repo.set_status(template_id, expected_revision, "active")
