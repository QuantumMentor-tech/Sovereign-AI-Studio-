"""
Generation preset Pydantic models — Step 35.
Enforces strict parameter bounds and safe stop sequences.
"""
from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, field_validator

from sovereign_backend.prompts.validation import validate_safe_text

__all__ = [
    "PresetStatus",
    "ParameterCompatibilityState",
    "PRESET_LIMITS",
    "GenerationPresetCreate",
    "GenerationPresetUpdate",
    "GenerationPresetRevisionAction",
    "GenerationPresetResponse",
    "GenerationPresetListResponse",
    "PresetCompatibilityRequest",
    "ParameterSupportEntry",
    "PresetCompatibilityResult",
]

PresetStatus = Literal["active", "archived"]
ParameterCompatibilityState = Literal["supported", "partially-supported", "unsupported", "unknown"]

PRESET_LIMITS = {
    "name_max": 120,
    "description_max": 2_000,
    "temperature_min": 0.0,
    "temperature_max": 2.0,
    "top_p_min_exclusive": 0.0,
    "top_p_max": 1.0,
    "top_k_min": 0,
    "top_k_max": 500,
    "repetition_penalty_min": 0.5,
    "repetition_penalty_max": 2.0,
    "maximum_new_tokens_min": 1,
    "maximum_new_tokens_max": 2_048,
    "seed_min": 0,
    "seed_max": 2_147_483_647,
    "stop_sequences_max": 8,
    "stop_sequence_length_max": 128,
}


def _validate_stop_sequences(seqs: list[str]) -> list[str]:
    if len(seqs) > PRESET_LIMITS["stop_sequences_max"]:
        raise ValueError(f"At most {PRESET_LIMITS['stop_sequences_max']} stop sequences allowed")
    cleaned: list[str] = []
    for item in seqs:
        validate_safe_text(
            item,
            "Stop sequence",
            PRESET_LIMITS["stop_sequence_length_max"],
            min_len=1,
        )
        cleaned.append(item)
    return cleaned


class GenerationPresetCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: str
    workspace_id: Optional[str] = None
    name: str
    description: Optional[str] = None
    temperature: float = 0.7
    top_p: float = 0.9
    top_k: int = 40
    repetition_penalty: float = 1.1
    maximum_new_tokens: int = 512
    seed: Optional[int] = None
    stop_sequences: list[str] = []

    @field_validator("project_id")
    @classmethod
    def _check_project(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("project_id is required")
        return v

    @field_validator("name")
    @classmethod
    def _check_name(cls, v: str) -> str:
        return validate_safe_text(v.strip(), "Preset name", PRESET_LIMITS["name_max"], min_len=1)

    @field_validator("description")
    @classmethod
    def _check_desc(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return validate_safe_text(v.strip(), "Preset description", PRESET_LIMITS["description_max"], min_len=0)

    @field_validator("temperature")
    @classmethod
    def _check_temp(cls, v: float) -> float:
        if v < 0.0 or v > 2.0:
            raise ValueError("temperature must be between 0.0 and 2.0")
        return float(v)

    @field_validator("top_p")
    @classmethod
    def _check_top_p(cls, v: float) -> float:
        if v <= 0.0 or v > 1.0:
            raise ValueError("top_p must be > 0.0 and <= 1.0")
        return float(v)

    @field_validator("top_k")
    @classmethod
    def _check_top_k(cls, v: int) -> int:
        if v < 0 or v > 500:
            raise ValueError("top_k must be between 0 and 500")
        return v

    @field_validator("repetition_penalty")
    @classmethod
    def _check_rep(cls, v: float) -> float:
        if v < 0.5 or v > 2.0:
            raise ValueError("repetition_penalty must be between 0.5 and 2.0")
        return float(v)

    @field_validator("maximum_new_tokens")
    @classmethod
    def _check_max_tokens(cls, v: int) -> int:
        if v < 1 or v > 2_048:
            raise ValueError("maximum_new_tokens must be between 1 and 2048")
        return v

    @field_validator("seed")
    @classmethod
    def _check_seed(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < 0 or v > 2_147_483_647):
            raise ValueError("seed must be null or between 0 and 2147483647")
        return v

    @field_validator("stop_sequences")
    @classmethod
    def _check_stops(cls, v: list[str]) -> list[str]:
        return _validate_stop_sequences(v)


class GenerationPresetUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_revision: int
    workspace_id: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    temperature: Optional[float] = None
    top_p: Optional[float] = None
    top_k: Optional[int] = None
    repetition_penalty: Optional[float] = None
    maximum_new_tokens: Optional[int] = None
    seed: Optional[int] = None
    clear_seed: bool = False
    stop_sequences: Optional[list[str]] = None

    @field_validator("expected_revision")
    @classmethod
    def _check_rev(cls, v: int) -> int:
        if v < 1:
            raise ValueError("expected_revision must be >= 1")
        return v

    @field_validator("name")
    @classmethod
    def _check_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return validate_safe_text(v.strip(), "Preset name", PRESET_LIMITS["name_max"], min_len=1)

    @field_validator("description")
    @classmethod
    def _check_desc(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return validate_safe_text(v.strip(), "Preset description", PRESET_LIMITS["description_max"], min_len=0)

    @field_validator("temperature")
    @classmethod
    def _check_temp(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and (v < 0.0 or v > 2.0):
            raise ValueError("temperature must be between 0.0 and 2.0")
        return float(v) if v is not None else None

    @field_validator("top_p")
    @classmethod
    def _check_top_p(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and (v <= 0.0 or v > 1.0):
            raise ValueError("top_p must be > 0.0 and <= 1.0")
        return float(v) if v is not None else None

    @field_validator("top_k")
    @classmethod
    def _check_top_k(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < 0 or v > 500):
            raise ValueError("top_k must be between 0 and 500")
        return v

    @field_validator("repetition_penalty")
    @classmethod
    def _check_rep(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and (v < 0.5 or v > 2.0):
            raise ValueError("repetition_penalty must be between 0.5 and 2.0")
        return float(v) if v is not None else None

    @field_validator("maximum_new_tokens")
    @classmethod
    def _check_max_tokens(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < 1 or v > 2_048):
            raise ValueError("maximum_new_tokens must be between 1 and 2048")
        return v

    @field_validator("seed")
    @classmethod
    def _check_seed(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < 0 or v > 2_147_483_647):
            raise ValueError("seed must be null or between 0 and 2147483647")
        return v

    @field_validator("stop_sequences")
    @classmethod
    def _check_stops(cls, v: Optional[list[str]]) -> Optional[list[str]]:
        if v is None:
            return None
        return _validate_stop_sequences(v)


class GenerationPresetRevisionAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int

    @field_validator("expected_revision")
    @classmethod
    def _check_rev(cls, v: int) -> int:
        if v < 1:
            raise ValueError("expected_revision must be >= 1")
        return v


class GenerationPresetResponse(BaseModel):
    model_config = {"frozen": True}

    preset_id: str
    project_id: str
    workspace_id: Optional[str] = None
    name: str
    description: Optional[str] = None
    temperature: float
    top_p: float
    top_k: int
    repetition_penalty: float
    maximum_new_tokens: int
    seed: Optional[int] = None
    stop_sequences: list[str] = []
    status: PresetStatus
    revision: int
    created_at: str
    updated_at: str
    archived_at: Optional[str] = None


class GenerationPresetListResponse(BaseModel):
    model_config = {"frozen": True}

    presets: list[GenerationPresetResponse]
    total: int


class PresetCompatibilityRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    runtime_adapter_id: str
    model_profile_id: Optional[str] = None


class ParameterSupportEntry(BaseModel):
    model_config = {"frozen": True}

    parameter: str
    state: ParameterCompatibilityState
    note: Optional[str] = None


class PresetCompatibilityResult(BaseModel):
    model_config = {"frozen": True}

    preset_id: str
    runtime_adapter_id: str
    overall_state: ParameterCompatibilityState
    parameters: list[ParameterSupportEntry]
    warnings: list[str] = []
