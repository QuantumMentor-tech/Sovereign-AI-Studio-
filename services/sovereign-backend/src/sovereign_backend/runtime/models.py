"""
Runtime adapter Pydantic models — Step 33.
No paths. No prompts. No raw stderr. No process IDs.
"""
from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "RuntimeState", "AdapterSupportState", "CompatibilityState",
    "ResourceAdvisoryState", "FinishReason",
    "AdapterInfo", "AdapterProbeResult", "ModelCompatibilityResult",
    "GenerateOnceRequest", "GenerateOnceResult", "RuntimeProfileOptions", "RuntimeStatus",
]

RuntimeState = Literal[
    "unavailable", "available", "preparing", "ready",
    "busy", "degraded", "failed", "stopped",
]
AdapterSupportState = Literal[
    "supported", "not-installed", "incompatible", "disabled", "unknown",
]
CompatibilityState = Literal[
    "compatible", "compatible-with-warning", "incompatible", "unknown",
]
ResourceAdvisoryState = Literal["safe", "warning", "blocked", "unknown"]
FinishReason = Literal[
    "completed", "maximum-tokens", "output-limit", "cancelled", "timeout", "runtime-error",
]


class AdapterInfo(BaseModel):
    """Safe adapter summary — no executable path."""
    model_config = {"frozen": True}
    adapter_id: str
    display_name: str
    adapter_version: str
    availability_state: AdapterSupportState
    runtime_version: Optional[str] = None
    supported_package_kinds: list[str] = []
    supported_compute_hints: list[str] = []
    last_probe_at: Optional[str] = None
    last_probe_error_code: Optional[str] = None


class AdapterProbeResult(BaseModel):
    """Result of probing a runtime adapter."""
    model_config = {"frozen": True}
    adapter_id: str
    availability_state: AdapterSupportState
    runtime_version: Optional[str] = None
    error_code: Optional[str] = None
    probed_at: str


class ModelCompatibilityResult(BaseModel):
    """Compatibility resolution for a model + adapter pair."""
    model_config = {"frozen": True}
    model_id: str
    adapter_id: str
    compatibility_state: CompatibilityState
    preferred_compute_hint: Optional[str] = None
    resource_advisory: ResourceAdvisoryState = "unknown"
    warnings: list[str] = []


class GenerateOnceRequest(BaseModel):
    """One-shot bounded inference request. Renderer must not supply paths or flags."""
    model_id: str
    prompt: str
    maximum_new_tokens: int = 32
    temperature: float = 0.7
    seed: Optional[int] = None


class RuntimeProfileOptions(BaseModel):
    """Validated internal runtime settings. Never accepts paths, flags, or environment values."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    compute_mode: Literal["cpu", "automatic", "accelerator-preferred"] = "automatic"
    context_size: int = Field(default=2048, ge=256, le=131_072)
    cpu_threads: int = Field(default=4, ge=1, le=256)
    batch_size: int = Field(default=512, ge=1, le=4_096)
    gpu_offload_layers: int = Field(default=0, ge=0, le=1_024)
    memory_map_enabled: bool = True
    memory_lock_enabled: bool = False
    execution_timeout_seconds: int = Field(default=120, ge=10, le=600)


class GenerateOnceResult(BaseModel):
    """Safe inference result. No prompt echo. No raw command. No paths."""
    model_config = {"frozen": True}
    job_id: str
    model_id: str
    adapter_id: str
    text: str
    finish_reason: FinishReason
    generated_token_count: Optional[int] = None
    duration_ms: Optional[float] = None
    runtime_warnings: list[str] = []


class RuntimeStatus(BaseModel):
    """Current runtime coordinator status."""
    model_config = {"frozen": True}
    state: RuntimeState
    active_model_id: Optional[str] = None
    active_adapter_id: Optional[str] = None
    active_job_id: Optional[str] = None
    available_adapters: list[str] = []
    warnings: list[str] = []
