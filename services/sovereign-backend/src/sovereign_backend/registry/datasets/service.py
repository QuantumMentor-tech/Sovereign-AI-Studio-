"""Dataset registry service — Step 28."""
from __future__ import annotations
import asyncio
from pathlib import Path
from sovereign_backend.registry.datasets.models import (
    DatasetRecord, DatasetCreateRequest, DatasetUpdateRequest,
    DatasetResponse, DatasetListResponse,
)
from sovereign_backend.registry.datasets.repository import DatasetRepository
from sovereign_backend.registry.source_validation import validate_source_path, refresh_availability

__all__ = ["DatasetService"]


def _to_response(r: DatasetRecord) -> DatasetResponse:
    return DatasetResponse(
        dataset_id=r.dataset_id, project_id=r.project_id, workspace_id=r.workspace_id,
        name=r.name, description=r.description, dataset_format=r.dataset_format,
        license_label=r.license_label, record_count=r.record_count,
        source_mode=r.source_mode, source_name=r.source_name, size_bytes=r.size_bytes,
        availability_state=r.availability_state, status=r.status, revision=r.revision,
        created_at=r.created_at, updated_at=r.updated_at, archived_at=r.archived_at,
    )


class DatasetService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._repo = DatasetRepository(db_path, busy_timeout_ms)

    async def list_datasets(self, project_id: str, status: str | None = None, query: str | None = None, limit: int = 50) -> DatasetListResponse:
        records = await asyncio.to_thread(self._repo.list_by_project, project_id, status, query, limit)
        return DatasetListResponse(datasets=[_to_response(r) for r in records], count=len(records))

    async def create_dataset(self, req: DatasetCreateRequest) -> tuple[DatasetResponse, str | None]:
        source_path = req.source_path
        source_name: str | None = None
        size_bytes: int | None = None
        availability_state = "unknown"
        if req.source_mode == "local-file":
            if source_path is None:
                return None, "source_path_required"  # type: ignore[return-value]
            try:
                info = await asyncio.to_thread(validate_source_path, source_path, "dataset")
                source_name = info.safe_name
                size_bytes = info.size_bytes
                availability_state = "available"
            except ValueError as exc:
                return None, str(exc)  # type: ignore[return-value]
        record = await asyncio.to_thread(
            self._repo.create, req.project_id, req.workspace_id, req.name, req.description,
            req.dataset_format, req.license_label, req.record_count,
            req.source_mode, source_path, source_name, size_bytes, availability_state,
        )
        return _to_response(record), None

    async def get_dataset(self, dataset_id: str) -> DatasetResponse | None:
        r = await asyncio.to_thread(self._repo.get, dataset_id)
        return _to_response(r) if r else None

    async def update_dataset(self, dataset_id: str, req: DatasetUpdateRequest) -> tuple[DatasetResponse, bool]:
        source_path = req.source_path
        source_name: str | None = None
        size_bytes: int | None = None
        avail: str | None = None
        if source_path is not None:
            try:
                info = await asyncio.to_thread(validate_source_path, source_path, "dataset")
                source_name = info.safe_name
                size_bytes = info.size_bytes
                avail = "available"
            except ValueError:
                return None, False  # type: ignore[return-value]
        result = await asyncio.to_thread(
            self._repo.update, dataset_id, req.name, req.description,
            req.license_label, req.record_count, source_path, source_name, size_bytes, avail, req.expected_revision,
        )
        if result is None:
            current = await asyncio.to_thread(self._repo.get, dataset_id)
            if current is None:
                raise ValueError("dataset_not_found")
            return _to_response(current), True
        return _to_response(result), False

    async def archive_dataset(self, dataset_id: str, expected_revision: int) -> tuple[DatasetResponse | None, bool]:
        result = await asyncio.to_thread(self._repo.archive, dataset_id, expected_revision)
        if result is None:
            current = await asyncio.to_thread(self._repo.get, dataset_id)
            return (_to_response(current), True) if current else (None, False)
        return _to_response(result), False

    async def restore_dataset(self, dataset_id: str, expected_revision: int) -> tuple[DatasetResponse | None, bool]:
        result = await asyncio.to_thread(self._repo.restore, dataset_id, expected_revision)
        if result is None:
            current = await asyncio.to_thread(self._repo.get, dataset_id)
            return (_to_response(current), True) if current else (None, False)
        return _to_response(result), False

    async def refresh_dataset(self, dataset_id: str) -> DatasetResponse | None:
        r = await asyncio.to_thread(self._repo.get, dataset_id)
        if r is None:
            return None
        avail, sn, sb = await asyncio.to_thread(refresh_availability, r.source_path)
        updated = await asyncio.to_thread(self._repo.update_availability, dataset_id, avail, sn, sb, r.revision)
        return _to_response(updated) if updated else _to_response(r)
