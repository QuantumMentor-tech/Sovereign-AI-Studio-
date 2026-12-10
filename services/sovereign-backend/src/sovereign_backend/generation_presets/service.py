"""
Generation preset service — Step 35.
Enforces project/workspace ownership and adapter compatibility checks.
"""
from __future__ import annotations
from pathlib import Path
from typing import Optional

from sovereign_backend.database.connection import open_connection
from sovereign_backend.generation_presets.compatibility import evaluate_preset_compatibility
from sovereign_backend.generation_presets.models import (
    GenerationPresetCreate,
    GenerationPresetListResponse,
    GenerationPresetResponse,
    GenerationPresetUpdate,
    PresetCompatibilityResult,
)
from sovereign_backend.generation_presets.repository import GenerationPresetRepository

__all__ = ["GenerationPresetService"]


class GenerationPresetService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms
        self._repo = GenerationPresetRepository(db_path, busy_timeout_ms)

    def _validate_ownership(self, project_id: str, workspace_id: Optional[str]) -> None:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            proj = conn.execute(
                "SELECT project_id FROM sovereign_projects WHERE project_id = ?",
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

    def list_presets(
        self,
        *,
        project_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
        include_archived: bool = False,
        limit: int = 100,
    ) -> GenerationPresetListResponse:
        items = self._repo.list_presets(
            project_id=project_id,
            workspace_id=workspace_id,
            include_archived=include_archived,
            limit=limit,
        )
        return GenerationPresetListResponse(presets=items, total=len(items))

    def get_preset(self, preset_id: str) -> Optional[GenerationPresetResponse]:
        return self._repo.get_preset(preset_id)

    def create_preset(self, req: GenerationPresetCreate) -> GenerationPresetResponse:
        self._validate_ownership(req.project_id, req.workspace_id)
        return self._repo.create_preset(
            project_id=req.project_id,
            workspace_id=req.workspace_id,
            name=req.name,
            description=req.description,
            temperature=req.temperature,
            top_p=req.top_p,
            top_k=req.top_k,
            repetition_penalty=req.repetition_penalty,
            maximum_new_tokens=req.maximum_new_tokens,
            seed=req.seed,
            stop_sequences=req.stop_sequences,
        )

    def update_preset(self, preset_id: str, req: GenerationPresetUpdate) -> Optional[GenerationPresetResponse]:
        existing = self._repo.get_preset(preset_id)
        if existing is None:
            return None
        updates = req.model_dump(exclude={"expected_revision"}, exclude_none=True)
        if "workspace_id" in updates:
            self._validate_ownership(existing.project_id, updates["workspace_id"])
        return self._repo.update_preset(preset_id, req.expected_revision, updates)

    def archive_preset(self, preset_id: str, expected_revision: int) -> Optional[GenerationPresetResponse]:
        return self._repo.set_status(preset_id, expected_revision, "archived")

    def restore_preset(self, preset_id: str, expected_revision: int) -> Optional[GenerationPresetResponse]:
        return self._repo.set_status(preset_id, expected_revision, "active")

    def check_compatibility(
        self,
        preset_id: str,
        runtime_adapter_id: str,
    ) -> Optional[PresetCompatibilityResult]:
        preset = self._repo.get_preset(preset_id)
        if preset is None:
            return None
        return evaluate_preset_compatibility(preset, runtime_adapter_id)
