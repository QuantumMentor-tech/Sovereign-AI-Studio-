"""Dataset registry models — Step 28."""
from __future__ import annotations
from pydantic import BaseModel, Field, field_validator
from sovereign_backend.registry.common import (
    DATASET_FORMATS, SOURCE_MODES, validate_name, validate_description,
    validate_optional_short,
)

__all__ = ["DatasetRecord", "DatasetCreateRequest", "DatasetUpdateRequest",
           "DatasetResponse", "DatasetListResponse"]


class DatasetRecord(BaseModel):
    model_config = {"frozen": True}
    dataset_id: str
    project_id: str
    workspace_id: str | None
    name: str
    description: str | None
    dataset_format: str
    license_label: str | None
    record_count: int | None
    source_mode: str
    source_path: str | None
    source_name: str | None
    size_bytes: int | None
    availability_state: str
    status: str
    revision: int
    created_at: str
    updated_at: str
    archived_at: str | None


class DatasetCreateRequest(BaseModel):
    model_config = {"extra": "forbid"}
    project_id: str
    workspace_id: str | None = None
    name: str
    description: str | None = None
    dataset_format: str
    license_label: str | None = None
    record_count: int | None = Field(default=None, ge=0)
    source_mode: str = "metadata-only"
    source_path: str | None = None

    @field_validator("name")
    @classmethod
    def _v(cls, v: str) -> str:
        return validate_name(v)

    @field_validator("description", mode="before")
    @classmethod
    def _vd(cls, v: object) -> str | None:
        return validate_description(str(v) if v is not None else None)

    @field_validator("dataset_format")
    @classmethod
    def _vf(cls, v: str) -> str:
        if v not in DATASET_FORMATS:
            raise ValueError(f"dataset_format must be one of {sorted(DATASET_FORMATS)}")
        return v

    @field_validator("source_mode")
    @classmethod
    def _vm(cls, v: str) -> str:
        if v not in SOURCE_MODES:
            raise ValueError(f"source_mode must be one of {sorted(SOURCE_MODES)}")
        return v

    @field_validator("license_label", mode="before")
    @classmethod
    def _vl(cls, v: object) -> str | None:
        return validate_optional_short(str(v) if v is not None else None, "license_label")


class DatasetUpdateRequest(BaseModel):
    model_config = {"extra": "forbid"}
    name: str | None = None
    description: str | None = None
    license_label: str | None = None
    record_count: int | None = Field(default=None, ge=0)
    source_path: str | None = None
    expected_revision: int = Field(ge=1)

    @field_validator("name", mode="before")
    @classmethod
    def _vn(cls, v: object) -> str | None:
        return validate_name(str(v)) if v is not None else None


class DatasetResponse(BaseModel):
    model_config = {"frozen": True}
    dataset_id: str
    project_id: str
    workspace_id: str | None
    name: str
    description: str | None
    dataset_format: str
    license_label: str | None
    record_count: int | None
    source_mode: str
    source_name: str | None
    size_bytes: int | None
    availability_state: str
    status: str
    revision: int
    created_at: str
    updated_at: str
    archived_at: str | None


class DatasetListResponse(BaseModel):
    model_config = {"frozen": True}
    datasets: list[DatasetResponse]
    count: int
