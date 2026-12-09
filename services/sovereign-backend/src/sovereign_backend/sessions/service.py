"""
Generation session service — Step 35.
Enforces project/workspace/model/profile ownership and non-mutating context preview.
"""
from __future__ import annotations
from pathlib import Path
from typing import Optional

from sovereign_backend.database.connection import open_connection
from sovereign_backend.generation_presets.repository import GenerationPresetRepository
from sovereign_backend.prompts.repository import PromptTemplateRepository
from sovereign_backend.sessions.context_planner import plan_context
from sovereign_backend.sessions.models import (
    ContextPlanResult,
    ContextPreviewRequest,
    GenerationSessionCreate,
    GenerationSessionListResponse,
    GenerationSessionResponse,
    GenerationSessionUpdate,
    SessionMessageListResponse,
)
from sovereign_backend.sessions.repository import GenerationSessionRepository

__all__ = ["GenerationSessionService"]


class GenerationSessionService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms
        self._repo = GenerationSessionRepository(db_path, busy_timeout_ms)
        self._prompt_repo = PromptTemplateRepository(db_path, busy_timeout_ms)
        self._preset_repo = GenerationPresetRepository(db_path, busy_timeout_ms)

    def _validate_references(
        self,
        *,
        project_id: str,
        workspace_id: Optional[str],
        model_id: str,
        model_profile_id: str,
        prompt_template_id: Optional[str],
        generation_preset_id: Optional[str],
    ) -> None:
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

            model = conn.execute(
                "SELECT model_id, status, availability_state FROM sovereign_models WHERE model_id = ?",
                (model_id,),
            ).fetchone()
            if model is None:
                raise ValueError(f"Model not found: {model_id}")
            if model["status"] != "active":
                raise ValueError("Model must be active")
            if model["availability_state"] == "missing":
                raise ValueError("Model is unavailable (missing)")

            profile = conn.execute(
                "SELECT profile_id, model_id, status FROM sovereign_model_profiles WHERE profile_id = ?",
                (model_profile_id,),
            ).fetchone()
            if profile is None:
                raise ValueError(f"Model profile not found: {model_profile_id}")
            if profile["model_id"] != model_id:
                raise ValueError("Profile does not belong to the selected model")
            if profile["status"] == "archived":
                raise ValueError("Archived profile cannot be selected")

        if prompt_template_id is not None:
            tpl = self._prompt_repo.get_template(prompt_template_id)
            if tpl is None:
                raise ValueError(f"Prompt template not found: {prompt_template_id}")
            if tpl.project_id != project_id:
                raise ValueError("Prompt template does not belong to project")
            if tpl.status == "archived":
                raise ValueError("Archived prompt template cannot be selected")

        if generation_preset_id is not None:
            preset = self._preset_repo.get_preset(generation_preset_id)
            if preset is None:
                raise ValueError(f"Generation preset not found: {generation_preset_id}")
            if preset.project_id != project_id:
                raise ValueError("Generation preset does not belong to project")
            if preset.status == "archived":
                raise ValueError("Archived generation preset cannot be selected")

    def _get_profile_and_model_context(
        self, model_id: str, model_profile_id: str
    ) -> tuple[int, Optional[int], str]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            prof = conn.execute(
                "SELECT context_size, runtime_adapter_id FROM sovereign_model_profiles WHERE profile_id = ?",
                (model_profile_id,),
            ).fetchone()
            if prof is None:
                raise ValueError(f"Model profile not found: {model_profile_id}")
            meta = conn.execute(
                "SELECT context_length FROM sovereign_model_metadata WHERE model_id = ?",
                (model_id,),
            ).fetchone()
        model_ctx = int(meta["context_length"]) if meta and meta["context_length"] else None
        return int(prof["context_size"]), model_ctx, str(prof["runtime_adapter_id"])

    def list_sessions(
        self,
        *,
        project_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
        model_id: Optional[str] = None,
        search: Optional[str] = None,
        include_archived: bool = False,
        limit: int = 100,
    ) -> GenerationSessionListResponse:
        items = self._repo.list_sessions(
            project_id=project_id,
            workspace_id=workspace_id,
            model_id=model_id,
            search=search,
            include_archived=include_archived,
            limit=limit,
        )
        return GenerationSessionListResponse(sessions=items, total=len(items))

    def get_session(self, session_id: str) -> Optional[GenerationSessionResponse]:
        return self._repo.get_session(session_id)

    def create_session(self, req: GenerationSessionCreate) -> GenerationSessionResponse:
        self._validate_references(
            project_id=req.project_id,
            workspace_id=req.workspace_id,
            model_id=req.model_id,
            model_profile_id=req.model_profile_id,
            prompt_template_id=req.prompt_template_id,
            generation_preset_id=req.generation_preset_id,
        )
        return self._repo.create_session(
            project_id=req.project_id,
            workspace_id=req.workspace_id,
            model_id=req.model_id,
            model_profile_id=req.model_profile_id,
            title=req.title,
            system_instruction=req.system_instruction,
            prompt_template_id=req.prompt_template_id,
            generation_preset_id=req.generation_preset_id,
            context_strategy=req.context_strategy,
        )

    def update_session(
        self, session_id: str, req: GenerationSessionUpdate
    ) -> Optional[GenerationSessionResponse]:
        existing = self._repo.get_session(session_id)
        if existing is None:
            return None

        target_ws = None if req.clear_workspace else (req.workspace_id if req.workspace_id is not None else existing.workspace_id)
        target_model = req.model_id if req.model_id is not None else existing.model_id
        target_profile = req.model_profile_id if req.model_profile_id is not None else existing.model_profile_id
        target_tpl = None if req.clear_prompt_template else (req.prompt_template_id if req.prompt_template_id is not None else existing.prompt_template_id)
        target_preset = None if req.clear_generation_preset else (req.generation_preset_id if req.generation_preset_id is not None else existing.generation_preset_id)

        self._validate_references(
            project_id=existing.project_id,
            workspace_id=target_ws,
            model_id=target_model,
            model_profile_id=target_profile,
            prompt_template_id=target_tpl,
            generation_preset_id=target_preset,
        )
        updates = req.model_dump(exclude={"expected_revision"}, exclude_none=True)
        return self._repo.update_session(session_id, req.expected_revision, updates)

    def archive_session(self, session_id: str, expected_revision: int) -> Optional[GenerationSessionResponse]:
        return self._repo.set_status(session_id, expected_revision, "archived")

    def restore_session(self, session_id: str, expected_revision: int) -> Optional[GenerationSessionResponse]:
        return self._repo.set_status(session_id, expected_revision, "active")

    def list_messages(self, session_id: str, limit: int = 500) -> Optional[SessionMessageListResponse]:
        if self._repo.get_session(session_id) is None:
            return None
        msgs = self._repo.list_messages(session_id, limit=limit)
        return SessionMessageListResponse(messages=msgs, total=len(msgs))

    def preview_context(
        self,
        session_id: str,
        req: ContextPreviewRequest,
    ) -> Optional[ContextPlanResult]:
        """Non-mutating context preview."""
        session = self._repo.get_session(session_id)
        if session is None:
            return None

        profile_ctx, model_ctx, _adapter_id = self._get_profile_and_model_context(
            session.model_id, session.model_profile_id
        )

        preset_id = req.generation_preset_id or session.generation_preset_id
        reserved_tokens = 512
        if preset_id:
            preset = self._preset_repo.get_preset(preset_id)
            if preset:
                reserved_tokens = preset.maximum_new_tokens

        tpl_id = req.prompt_template_id or session.prompt_template_id
        instruction_content: Optional[str] = None
        if tpl_id:
            tpl = self._prompt_repo.get_template(tpl_id)
            if tpl and tpl.template_kind == "instruction":
                instruction_content = tpl.content

        messages = self._repo.list_messages(session_id)
        return plan_context(
            profile_context_size=profile_ctx,
            model_context_length=model_ctx,
            reserved_generation_tokens=reserved_tokens,
            system_instruction=session.system_instruction,
            instruction_template_content=instruction_content,
            messages=messages,
            draft_user_content=req.draft_content,
            context_strategy=req.context_strategy or session.context_strategy,
            recent_message_count=req.recent_message_count,
            selected_message_ids=req.selected_message_ids,
        )
