"""Artifact registry models — Step 28."""
from __future__ import annotations
from pydantic import BaseModel, Field, field_validator
from sovereign_backend.registry.common import (
    ARTIFACT_TYPES, SOURCE_MODES, validate_name, validate_description,
    validate_optional_short,
)

__all__ = ["ArtifactRecord", "ArtifactCreateRequest", "ArtifactUpdateRequest",
           "ArtifactResponse", "ArtifactListResponse"]


class ArtifactRecord(BaseModel):
    model_config = {"frozen": True}
    artifact_id: str
    project_id: str
    workspace_id: str | None
    name: str
    description: str | None
    artifact_type: str
    media_type: str | None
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


class ArtifactCreateRequest(BaseModel):
    model_config = {"extra": "forbid"}
    project_id: str
    workspace_id: str | None = None
    name: str
    description: str | None = None
    artifact_type: str
    media_type: str | None = None
    source_mode: str = "metadata-only"
    source_path: str | None = None

    @field_validator("name")
    @classmethod
    def _vn(cls, v: str) -> str:
        return validate_name(v)

    @field_validator("description", mode="before")
    @classmethod
    def _vd(cls, v: object) -> str | None:
        return validate_description(str(v) if v is not None else None)

    @field_validator("artifact_type")
    @classmethod
    def _vt(cls, v: str) -> str:
        if v not in ARTIFACT_TYPES:
            raise ValueError(f"artifact_type must be one of {sorted(ARTIFACT_TYPES)}")
        return v

    @field_validator("source_mode")
    @classmethod
    def _vm(cls, v: str) -> str:
        if v not in SOURCE_MODES:
            raise ValueError(f"source_mode must be one of {sorted(SOURCE_MODES)}")
        return v

    @field_validator("media_type", mode="before")
    @classmethod
    def _vmt(cls, v: object) -> str | None:
        return validate_optional_short(str(v) if v is not None else None, "media_type")


class ArtifactUpdateRequest(BaseModel):
    model_config = {"extra": "forbid"}
    name: str | None = None
    description: str | None = None
    media_type: str | None = None
    source_path: str | None = None
    expected_revision: int = Field(ge=1)

    @field_validator("name", mode="before")
    @classmethod
    def _vn(cls, v: object) -> str | None:
        return validate_name(str(v)) if v is not None else None


class ArtifactResponse(BaseModel):
    model_config = {"frozen": True}
    artifact_id: str
    project_id: str
    workspace_id: str | None
    name: str
    description: str | None
    artifact_type: str
    media_type: str | None
    source_mode: str
    source_name: str | None
    size_bytes: int | None
    availability_state: str
    status: str
    revision: int
    created_at: str
    updated_at: str
    archived_at: str | None


class ArtifactListResponse(BaseModel):
    model_config = {"frozen": True}
    artifacts: list[ArtifactResponse]
    count: int
