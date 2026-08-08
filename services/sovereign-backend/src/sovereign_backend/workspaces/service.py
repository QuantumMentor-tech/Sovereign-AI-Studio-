"""Workspace and selection service — Step 27."""
from __future__ import annotations
import asyncio
import logging
from pathlib import Path

from sovereign_backend.workspaces.models import (
    WorkspaceRecord, WorkspaceCreateRequest, WorkspaceUpdateRequest,
    WorkspaceResponse, WorkspaceListResponse,
    SelectionRecord, SelectionUpdateRequest, SelectionResponse,
)
from sovereign_backend.workspaces.repository import WorkspaceRepository

__all__ = ["WorkspaceService"]
logger = logging.getLogger(__name__)


def _to_ws_response(r: WorkspaceRecord) -> WorkspaceResponse:
    return WorkspaceResponse(
        workspace_id=r.workspace_id, project_id=r.project_id, name=r.name,
        description=r.description, workspace_type=r.workspace_type,
        status=r.status, revision=r.revision, created_at=r.created_at,
        updated_at=r.updated_at, archived_at=r.archived_at,
    )


def _to_sel_response(r: SelectionRecord) -> SelectionResponse:
    return SelectionResponse(
        active_project_id=r.active_project_id,
        active_workspace_id=r.active_workspace_id,
        revision=r.revision,
        updated_at=r.updated_at,
    )


class WorkspaceService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._repo = WorkspaceRepository(db_path, busy_timeout_ms)

    async def list_workspaces(
        self, project_id: str, status: str | None = None,
        query: str | None = None, limit: int = 50,
    ) -> WorkspaceListResponse:
        records = await asyncio.to_thread(
            self._repo.list_by_project, project_id, status, query, limit
        )
        return WorkspaceListResponse(workspaces=[_to_ws_response(r) for r in records], count=len(records))

    async def create_workspace(
        self, project_id: str, req: WorkspaceCreateRequest
    ) -> tuple[WorkspaceResponse, str | None]:
        existing = await asyncio.to_thread(
            self._repo.get_by_name_in_project, project_id, req.name
        )
        if existing is not None:
            return _to_ws_response(existing), "workspace_name_conflict"
        record = await asyncio.to_thread(
            self._repo.create, project_id, req.name, req.description, req.workspace_type
        )
        return _to_ws_response(record), None

    async def get_workspace(self, workspace_id: str) -> WorkspaceResponse | None:
        record = await asyncio.to_thread(self._repo.get, workspace_id)
        return _to_ws_response(record) if record else None

    async def update_workspace(
        self, workspace_id: str, req: WorkspaceUpdateRequest
    ) -> tuple[WorkspaceResponse, bool]:
        result = await asyncio.to_thread(
            self._repo.update, workspace_id, req.name, req.description, req.expected_revision
        )
        if result is None:
            current = await asyncio.to_thread(self._repo.get, workspace_id)
            if current is None:
                raise ValueError("workspace_not_found")
            return _to_ws_response(current), True
        return _to_ws_response(result), False

    async def archive_workspace(
        self, workspace_id: str, expected_revision: int
    ) -> tuple[WorkspaceResponse | None, bool]:
        result = await asyncio.to_thread(self._repo.archive, workspace_id, expected_revision)
        if result is None:
            current = await asyncio.to_thread(self._repo.get, workspace_id)
            if current is None:
                return None, False
            return _to_ws_response(current), True
        # Clear selection if needed
        await asyncio.to_thread(self._repo.clear_selection_for_workspace, workspace_id)
        return _to_ws_response(result), False

    async def restore_workspace(
        self, workspace_id: str, expected_revision: int
    ) -> tuple[WorkspaceResponse | None, bool, str | None]:
        """Returns (response, conflict, error_message)."""
        result = await asyncio.to_thread(self._repo.restore, workspace_id, expected_revision)
        if result is None:
            current = await asyncio.to_thread(self._repo.get, workspace_id)
            if current is None:
                return None, False, "workspace_not_found"
            # Could be conflict or parent archived
            if current.status == "archived":
                return _to_ws_response(current), False, "workspace_parent_archived"
            return _to_ws_response(current), True, None
        return _to_ws_response(result), False, None

    async def get_selection(self) -> SelectionResponse:
        record = await asyncio.to_thread(self._repo.get_selection)
        return _to_sel_response(record)

    async def set_selection(
        self, req: SelectionUpdateRequest
    ) -> tuple[SelectionResponse, bool]:
        result = await asyncio.to_thread(
            self._repo.set_selection,
            req.active_project_id,
            req.active_workspace_id,
            req.expected_revision,
        )
        if result is None:
            current = await asyncio.to_thread(self._repo.get_selection)
            return _to_sel_response(current), True
        return _to_sel_response(result), False
