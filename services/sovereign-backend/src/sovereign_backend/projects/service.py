"""Project service — Step 27."""
from __future__ import annotations
import asyncio
import logging
from pathlib import Path

from sovereign_backend.projects.models import (
    ProjectRecord, ProjectCreateRequest, ProjectUpdateRequest,
    ProjectResponse, ProjectListResponse,
)
from sovereign_backend.projects.repository import ProjectRepository

__all__ = ["ProjectService"]
logger = logging.getLogger(__name__)


def _to_response(r: ProjectRecord) -> ProjectResponse:
    return ProjectResponse(
        project_id=r.project_id, name=r.name, description=r.description,
        status=r.status, revision=r.revision, created_at=r.created_at,
        updated_at=r.updated_at, archived_at=r.archived_at,
    )


class ProjectService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._repo = ProjectRepository(db_path, busy_timeout_ms)

    async def list_projects(
        self, status: str | None = None, query: str | None = None, limit: int = 50,
    ) -> ProjectListResponse:
        records = await asyncio.to_thread(self._repo.list_projects, status, query, limit)
        return ProjectListResponse(projects=[_to_response(r) for r in records], count=len(records))

    async def create_project(self, req: ProjectCreateRequest) -> tuple[ProjectResponse, str | None]:
        """Returns (response, error_code). error_code='name_conflict' if duplicate."""
        existing = await asyncio.to_thread(self._repo.get_by_name, req.name)
        if existing is not None:
            return _to_response(existing), "project_name_conflict"
        record = await asyncio.to_thread(self._repo.create, req.name, req.description)
        return _to_response(record), None

    async def get_project(self, project_id: str) -> ProjectResponse | None:
        record = await asyncio.to_thread(self._repo.get, project_id)
        return _to_response(record) if record else None

    async def update_project(
        self, project_id: str, req: ProjectUpdateRequest
    ) -> tuple[ProjectResponse, bool]:
        """Returns (response, conflict)."""
        if req.name is not None:
            existing = await asyncio.to_thread(self._repo.get_by_name, req.name, project_id)
            if existing is not None:
                current = await asyncio.to_thread(self._repo.get, project_id)
                return (_to_response(current) if current else _to_response(existing)), False
        result = await asyncio.to_thread(
            self._repo.update, project_id, req.name, req.description, req.expected_revision
        )
        if result is None:
            current = await asyncio.to_thread(self._repo.get, project_id)
            if current is None:
                raise ValueError("project_not_found")
            return _to_response(current), True
        return _to_response(result), False

    async def archive_project(
        self, project_id: str, expected_revision: int
    ) -> tuple[ProjectResponse | None, bool]:
        result = await asyncio.to_thread(self._repo.archive, project_id, expected_revision)
        if result is None:
            current = await asyncio.to_thread(self._repo.get, project_id)
            if current is None:
                return None, False
            return _to_response(current), True
        return _to_response(result), False

    async def restore_project(
        self, project_id: str, expected_revision: int
    ) -> tuple[ProjectResponse | None, bool]:
        result = await asyncio.to_thread(self._repo.restore, project_id, expected_revision)
        if result is None:
            current = await asyncio.to_thread(self._repo.get, project_id)
            if current is None:
                return None, False
            return _to_response(current), True
        return _to_response(result), False
