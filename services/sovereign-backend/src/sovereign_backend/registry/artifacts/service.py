"""Artifact registry service — Step 28."""
from __future__ import annotations
import asyncio
from pathlib import Path
from sovereign_backend.registry.artifacts.models import (
    ArtifactRecord, ArtifactCreateRequest, ArtifactUpdateRequest,
    ArtifactResponse, ArtifactListResponse,
)
from sovereign_backend.registry.artifacts.repository import ArtifactRepository
from sovereign_backend.registry.source_validation import validate_source_path, refresh_availability

__all__ = ["ArtifactService"]


def _to_response(r: ArtifactRecord) -> ArtifactResponse:
    return ArtifactResponse(
        artifact_id=r.artifact_id, project_id=r.project_id, workspace_id=r.workspace_id,
        name=r.name, description=r.description, artifact_type=r.artifact_type,
        media_type=r.media_type, source_mode=r.source_mode, source_name=r.source_name,
        size_bytes=r.size_bytes, availability_state=r.availability_state, status=r.status,
        revision=r.revision, created_at=r.created_at, updated_at=r.updated_at, archived_at=r.archived_at,
    )


class ArtifactService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._repo = ArtifactRepository(db_path, busy_timeout_ms)

    async def list_artifacts(self, project_id: str, status: str | None = None, query: str | None = None, limit: int = 50) -> ArtifactListResponse:
        records = await asyncio.to_thread(self._repo.list_by_project, project_id, status, query, limit)
        return ArtifactListResponse(artifacts=[_to_response(r) for r in records], count=len(records))

    async def create_artifact(self, req: ArtifactCreateRequest) -> tuple[ArtifactResponse, str | None]:
        source_path = req.source_path
        source_name: str | None = None
        size_bytes: int | None = None
        availability_state = "unknown"
        if req.source_mode == "local-file":
            if source_path is None:
                return None, "source_path_required"  # type: ignore[return-value]
            try:
                info = await asyncio.to_thread(validate_source_path, source_path, "artifact")
                source_name = info.safe_name
                size_bytes = info.size_bytes
                availability_state = "available"
            except ValueError as exc:
                return None, str(exc)  # type: ignore[return-value]
        record = await asyncio.to_thread(
            self._repo.create, req.project_id, req.workspace_id, req.name, req.description,
            req.artifact_type, req.media_type, req.source_mode, source_path,
            source_name, size_bytes, availability_state,
        )
        return _to_response(record), None

    async def get_artifact(self, artifact_id: str) -> ArtifactResponse | None:
        r = await asyncio.to_thread(self._repo.get, artifact_id)
        return _to_response(r) if r else None

    async def update_artifact(self, artifact_id: str, req: ArtifactUpdateRequest) -> tuple[ArtifactResponse, bool]:
        source_path = req.source_path
        source_name: str | None = None
        size_bytes: int | None = None
        avail: str | None = None
        if source_path is not None:
            try:
                info = await asyncio.to_thread(validate_source_path, source_path, "artifact")
                source_name = info.safe_name
                size_bytes = info.size_bytes
                avail = "available"
            except ValueError:
                return None, False  # type: ignore[return-value]
        result = await asyncio.to_thread(
            self._repo.update, artifact_id, req.name, req.description,
            req.media_type, source_path, source_name, size_bytes, avail, req.expected_revision,
        )
        if result is None:
            current = await asyncio.to_thread(self._repo.get, artifact_id)
            if current is None:
                raise ValueError("artifact_not_found")
            return _to_response(current), True
        return _to_response(result), False

    async def archive_artifact(self, artifact_id: str, expected_revision: int) -> tuple[ArtifactResponse | None, bool]:
        result = await asyncio.to_thread(self._repo.archive, artifact_id, expected_revision)
        if result is None:
            current = await asyncio.to_thread(self._repo.get, artifact_id)
            return (_to_response(current), True) if current else (None, False)
        return _to_response(result), False

    async def restore_artifact(self, artifact_id: str, expected_revision: int) -> tuple[ArtifactResponse | None, bool]:
        result = await asyncio.to_thread(self._repo.restore, artifact_id, expected_revision)
        if result is None:
            current = await asyncio.to_thread(self._repo.get, artifact_id)
            return (_to_response(current), True) if current else (None, False)
        return _to_response(result), False

    async def refresh_artifact(self, artifact_id: str) -> ArtifactResponse | None:
        r = await asyncio.to_thread(self._repo.get, artifact_id)
        if r is None:
            return None
        avail, sn, sb = await asyncio.to_thread(refresh_availability, r.source_path)
        updated = await asyncio.to_thread(self._repo.update_availability, artifact_id, avail, sn, sb, r.revision)
        return _to_response(updated) if updated else _to_response(r)
