"""Model registry service — Step 28."""
from __future__ import annotations
import asyncio
import logging
from pathlib import Path

from sovereign_backend.registry.models.models import (
    ModelRecord, ModelCreateRequest, ModelUpdateRequest,
    ModelResponse, ModelListResponse,
)
from sovereign_backend.registry.models.repository import ModelRepository
from sovereign_backend.registry.source_validation import validate_source_path, refresh_availability

__all__ = ["ModelService"]
logger = logging.getLogger(__name__)


def _to_response(r: ModelRecord) -> ModelResponse:
    return ModelResponse(
        model_id=r.model_id, project_id=r.project_id, workspace_id=r.workspace_id,
        name=r.name, description=r.description, model_family=r.model_family,
        model_format=r.model_format, parameter_count=r.parameter_count,
        quantization=r.quantization, source_mode=r.source_mode,
        source_name=r.source_name, size_bytes=r.size_bytes,
        availability_state=r.availability_state, status=r.status,
        revision=r.revision, created_at=r.created_at,
        updated_at=r.updated_at, archived_at=r.archived_at,
    )


class ModelService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._repo = ModelRepository(db_path, busy_timeout_ms)

    async def list_models(
        self, project_id: str,
        status: str | None = None,
        query: str | None = None,
        limit: int = 50,
    ) -> ModelListResponse:
        records = await asyncio.to_thread(self._repo.list_by_project, project_id, status, query, limit)
        return ModelListResponse(models=[_to_response(r) for r in records], count=len(records))

    async def create_model(
        self, req: ModelCreateRequest
    ) -> tuple[ModelResponse, str | None]:
        # Validate source if local-file
        source_path = req.source_path
        source_name: str | None = None
        size_bytes: int | None = None
        availability_state = "unknown"

        if req.source_mode == "local-file":
            if source_path is None:
                return None, "source_path_required"  # type: ignore[return-value]
            try:
                info = await asyncio.to_thread(validate_source_path, source_path, "model")
                source_name = info.safe_name
                size_bytes = info.size_bytes
                availability_state = "available"
            except ValueError as exc:
                return None, str(exc)  # type: ignore[return-value]

        record = await asyncio.to_thread(
            self._repo.create,
            req.project_id, req.workspace_id,
            req.name, req.description,
            req.model_family, req.model_format,
            req.parameter_count, req.quantization,
            req.source_mode, source_path,
            source_name, size_bytes, availability_state,
        )
        return _to_response(record), None

    async def get_model(self, model_id: str) -> ModelResponse | None:
        record = await asyncio.to_thread(self._repo.get, model_id)
        return _to_response(record) if record else None

    async def update_model(
        self, model_id: str, req: ModelUpdateRequest
    ) -> tuple[ModelResponse, bool]:
        source_path = req.source_path
        source_name: str | None = None
        size_bytes: int | None = None
        avail: str | None = None

        if source_path is not None:
            try:
                info = await asyncio.to_thread(validate_source_path, source_path, "model")
                source_name = info.safe_name
                size_bytes = info.size_bytes
                avail = "available"
            except ValueError:
                return None, False  # type: ignore[return-value]

        result = await asyncio.to_thread(
            self._repo.update,
            model_id, req.name, req.description,
            req.model_family, req.parameter_count, req.quantization,
            source_path, source_name, size_bytes, avail,
            req.expected_revision,
        )
        if result is None:
            current = await asyncio.to_thread(self._repo.get, model_id)
            if current is None:
                raise ValueError("model_not_found")
            return _to_response(current), True
        return _to_response(result), False

    async def archive_model(self, model_id: str, expected_revision: int) -> tuple[ModelResponse | None, bool]:
        result = await asyncio.to_thread(self._repo.archive, model_id, expected_revision)
        if result is None:
            current = await asyncio.to_thread(self._repo.get, model_id)
            if current is None:
                return None, False
            return _to_response(current), True
        return _to_response(result), False

    async def restore_model(self, model_id: str, expected_revision: int) -> tuple[ModelResponse | None, bool]:
        result = await asyncio.to_thread(self._repo.restore, model_id, expected_revision)
        if result is None:
            current = await asyncio.to_thread(self._repo.get, model_id)
            if current is None:
                return None, False
            return _to_response(current), True
        return _to_response(result), False

    async def refresh_model(self, model_id: str) -> ModelResponse | None:
        record = await asyncio.to_thread(self._repo.get, model_id)
        if record is None:
            return None
        avail, safe_name, size = await asyncio.to_thread(refresh_availability, record.source_path)
        updated = await asyncio.to_thread(
            self._repo.update_availability,
            model_id, avail, safe_name, size, record.revision,
        )
        return _to_response(updated) if updated else _to_response(record)
