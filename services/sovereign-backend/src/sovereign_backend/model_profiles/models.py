"""
Model profile Pydantic models — Step 34.
No paths. No prompts. No environment variables.
"""
from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, field_validator

__all__ = [
    "ComputeMode", "ProfileStatus", "ProfileCompatibilityState",
    "ModelFamilyCreate", "ModelFamilyResponse",
    "ModelVariantResponse", "ModelVariantUpdate",
    "ProfileCreate", "ProfileUpdate", "ProfileResponse",
    "ProfileCompatibilityResult", "MemoryEstimate",
    "ProfileRecommendation", "ProfileTestResult",
]

ComputeMode = Literal["cpu", "automatic", "accelerator-preferred"]
ProfileStatus = Literal["active", "archived"]
ProfileCompatibilityState = Literal["compatible", "compatible-with-warning", "incompatible", "unknown"]

# Hard limits
_MAX_NAME = 100
_MAX_DESC = 2000
_MIN_CTX, _MAX_CTX = 256, 131_072
_MIN_THREADS, _MAX_THREADS = 1, 256
_MIN_BATCH, _MAX_BATCH = 1, 4_096
_MIN_GPU, _MAX_GPU = 0, 1_024
_MIN_TIMEOUT, _MAX_TIMEOUT = 10, 600


class ModelFamilyCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: str
    name: str
    description: Optional[str] = None
    architecture_hint: Optional[str] = None


class ModelFamilyResponse(BaseModel):
    model_config = {"frozen": True}
    family_id: str
    project_id: str
    name: str
    description: Optional[str] = None
    architecture_hint: Optional[str] = None
    parameter_count: Optional[int] = None
    revision: int
    created_at: str
    updated_at: str


class ModelVariantResponse(BaseModel):
    model_config = {"frozen": True}
    variant_id: str
    family_id: Optional[str] = None
    model_id: str
    quantization: str
    quantization_original_label: Optional[str] = None
    quantization_confidence: str
    runtime_compatibility: list[str] = []
    revision: int
    created_at: str
    updated_at: str


class ModelVariantUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quantization: Optional[str] = None
    family_id: Optional[str] = None


class ProfileCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    description: Optional[str] = None
    runtime_adapter_id: str
    compute_mode: ComputeMode = "automatic"
    context_size: int = 2048
    cpu_threads: int = 4
    batch_size: int = 512
    gpu_offload_layers: int = 0
    memory_map_enabled: bool = True
    memory_lock_enabled: bool = False
    execution_timeout_seconds: int = 120

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = v.strip()
        if not v or len(v) > _MAX_NAME:
            raise ValueError(f"Profile name must be 1–{_MAX_NAME} characters")
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > _MAX_DESC:
            raise ValueError(f"Description must not exceed {_MAX_DESC} characters")
        return v

    @field_validator("context_size")
    @classmethod
    def validate_context_size(cls, v: int) -> int:
        if not (_MIN_CTX <= v <= _MAX_CTX):
            raise ValueError(f"Context size must be {_MIN_CTX}–{_MAX_CTX}")
        return v

    @field_validator("cpu_threads")
    @classmethod
    def validate_threads(cls, v: int) -> int:
        if not (_MIN_THREADS <= v <= _MAX_THREADS):
            raise ValueError(f"CPU threads must be {_MIN_THREADS}–{_MAX_THREADS}")
        return v

    @field_validator("batch_size")
    @classmethod
    def validate_batch(cls, v: int) -> int:
        if not (_MIN_BATCH <= v <= _MAX_BATCH):
            raise ValueError(f"Batch size must be {_MIN_BATCH}–{_MAX_BATCH}")
        return v

    @field_validator("gpu_offload_layers")
    @classmethod
    def validate_gpu_layers(cls, v: int) -> int:
        if not (_MIN_GPU <= v <= _MAX_GPU):
            raise ValueError(f"GPU offload layers must be {_MIN_GPU}–{_MAX_GPU}")
        return v

    @field_validator("execution_timeout_seconds")
    @classmethod
    def validate_timeout(cls, v: int) -> int:
        if not (_MIN_TIMEOUT <= v <= _MAX_TIMEOUT):
            raise ValueError(f"Timeout must be {_MIN_TIMEOUT}–{_MAX_TIMEOUT} seconds")
        return v


class ProfileUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Optional[str] = None
    description: Optional[str] = None
    compute_mode: Optional[ComputeMode] = None
    context_size: Optional[int] = None
    cpu_threads: Optional[int] = None
    batch_size: Optional[int] = None
    gpu_offload_layers: Optional[int] = None
    memory_map_enabled: Optional[bool] = None
    memory_lock_enabled: Optional[bool] = None
    execution_timeout_seconds: Optional[int] = None
    expected_revision: int = 0

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return ProfileCreate.validate_name(v)

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        return ProfileCreate.validate_description(v)

    @field_validator("context_size")
    @classmethod
    def validate_context_size(cls, v: Optional[int]) -> Optional[int]:
        return None if v is None else ProfileCreate.validate_context_size(v)

    @field_validator("cpu_threads")
    @classmethod
    def validate_threads(cls, v: Optional[int]) -> Optional[int]:
        return None if v is None else ProfileCreate.validate_threads(v)

    @field_validator("batch_size")
    @classmethod
    def validate_batch(cls, v: Optional[int]) -> Optional[int]:
        return None if v is None else ProfileCreate.validate_batch(v)

    @field_validator("gpu_offload_layers")
    @classmethod
    def validate_gpu_layers(cls, v: Optional[int]) -> Optional[int]:
        return None if v is None else ProfileCreate.validate_gpu_layers(v)

    @field_validator("execution_timeout_seconds")
    @classmethod
    def validate_timeout(cls, v: Optional[int]) -> Optional[int]:
        return None if v is None else ProfileCreate.validate_timeout(v)


class ProfileResponse(BaseModel):
    model_config = {"frozen": True}
    profile_id: str
    model_id: str
    name: str
    description: Optional[str] = None
    runtime_adapter_id: str
    compute_mode: str
    context_size: int
    cpu_threads: int
    batch_size: int
    gpu_offload_layers: int
    memory_map_enabled: bool
    memory_lock_enabled: bool
    execution_timeout_seconds: int
    status: ProfileStatus
    is_default: bool
    revision: int
    created_at: str
    updated_at: str
    archived_at: Optional[str] = None


class ProfileCompatibilityResult(BaseModel):
    model_config = {"frozen": True}
    profile_id: str
    model_id: str
    compatibility_state: ProfileCompatibilityState
    warnings: list[str] = []
    reasons: list[str] = []


class MemoryEstimate(BaseModel):
    model_config = {"frozen": True}
    model_id: str
    estimated_minimum_bytes: Optional[int] = None
    estimated_recommended_bytes: Optional[int] = None
    confidence: str = "unknown"
    assumptions: list[str] = []


class ProfileRecommendation(BaseModel):
    model_config = {"frozen": True}
    recommendation_id: str
    model_id: str
    resource_tier: Optional[str] = None
    suggested_compute_mode: Optional[str] = None
    suggested_context_size: Optional[int] = None
    suggested_cpu_threads: Optional[int] = None
    suggested_batch_size: Optional[int] = None
    suggested_gpu_offload_layers: Optional[int] = None
    memory_map_recommended: Optional[bool] = None
    warnings: list[str] = []
    reasons: list[str] = []
    confidence: str = "unknown"
    expires_at: str


class ProfileTestResult(BaseModel):
    model_config = {"frozen": True}
    job_id: str
    profile_id: str
    model_id: str
    status: str
    finish_reason: Optional[str] = None
    duration_ms: Optional[float] = None
    warnings: list[str] = []
    compatibility_state: ProfileCompatibilityState = "unknown"
