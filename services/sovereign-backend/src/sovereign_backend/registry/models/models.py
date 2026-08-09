"""Model registry Pydantic models — Step 28."""
from __future__ import annotations
from pydantic import BaseModel, Field, field_validator
from sovereign_backend.registry.common import (
    MODEL_FORMATS, SOURCE_MODES, validate_name, validate_description,
    validate_optional_short,
)

__all__ = [
    "ModelRecord", "ModelCreateRequest", "ModelUpdateRequest",
    "ModelResponse", "ModelListResponse",
]


class ModelRecord(BaseModel):
    model_config = {"frozen": True}
    model_id: str
    project_id: str
    workspace_id: str | None
    name: str
    description: str | None
    model_family: str | None
    model_format: str
    parameter_count: int | None
    quantization: str | None
    source_mode: str
    source_path: str | None  # private — never returned via API
    source_name: str | None
    size_bytes: int | None
    availability_state: str
    status: str
    revision: int
    created_at: str
    updated_at: str
    archived_at: str | None


class ModelCreateRequest(BaseModel):
    model_config = {"extra": "forbid"}
    project_id: str
    workspace_id: str | None = None
    name: str
    description: str | None = None
    model_family: str | None = None
    model_format: str
    parameter_count: int | None = Field(default=None, ge=0)
    quantization: str | None = None
    source_mode: str = "metadata-only"
    source_path: str | None = None  # injected by Electron main only

    @field_validator("name")
    @classmethod
    def _v_name(cls, v: str) -> str:
        return validate_name(v)

    @field_validator("description", mode="before")
    @classmethod
    def _v_desc(cls, v: object) -> str | None:
        return validate_description(str(v) if v is not None else None)

    @field_validator("model_format")
    @classmethod
    def _v_format(cls, v: str) -> str:
        if v not in MODEL_FORMATS:
            raise ValueError(f"model_format must be one of {sorted(MODEL_FORMATS)}")
        return v

    @field_validator("source_mode")
    @classmethod
    def _v_mode(cls, v: str) -> str:
        if v not in SOURCE_MODES:
            raise ValueError(f"source_mode must be one of {sorted(SOURCE_MODES)}")
        return v

    @field_validator("model_family", mode="before")
    @classmethod
    def _v_family(cls, v: object) -> str | None:
        return validate_optional_short(str(v) if v is not None else None, "model_family")

    @field_validator("quantization", mode="before")
    @classmethod
    def _v_quant(cls, v: object) -> str | None:
        return validate_optional_short(str(v) if v is not None else None, "quantization", 80)


class ModelUpdateRequest(BaseModel):
    model_config = {"extra": "forbid"}
    name: str | None = None
    description: str | None = None
    model_family: str | None = None
    parameter_count: int | None = Field(default=None, ge=0)
    quantization: str | None = None
    source_path: str | None = None  # injected by Electron main only
    expected_revision: int = Field(ge=1)

    @field_validator("name", mode="before")
    @classmethod
    def _v_name(cls, v: object) -> str | None:
        if v is None:
            return None
        return validate_name(str(v))


class ModelResponse(BaseModel):
    """Safe response — no source_path."""
    model_config = {"frozen": True}
    model_id: str
    project_id: str
    workspace_id: str | None
    name: str
    description: str | None
    model_family: str | None
    model_format: str
    parameter_count: int | None
    quantization: str | None
    source_mode: str
    source_name: str | None
    size_bytes: int | None
    availability_state: str
    status: str
    revision: int
    created_at: str
    updated_at: str
    archived_at: str | None


class ModelListResponse(BaseModel):
    model_config = {"frozen": True}
    models: list[ModelResponse]
    count: int
