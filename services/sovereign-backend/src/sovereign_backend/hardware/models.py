"""
Normalized hardware capability models — Step 31.
No hostnames, serials, UUIDs, MACs, paths, or usernames.
"""
from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel

# ── Literals ────────────────────────────────────────────────────────────────

DeviceKind = Literal["cpu", "gpu", "accelerator"]
ComputeBackendHint = Literal["cpu", "cuda", "rocm", "metal", "directml", "unknown"]
ConfidenceLevel = Literal["verified", "reported", "inferred", "unknown"]
SupportState = Literal["detected", "not-detected", "unavailable", "unknown"]
SovereignSupportState = Literal["supported", "not-yet-supported", "unsupported", "unknown"]
ResourceTier = Literal["constrained", "standard", "capable", "high-capacity", "unknown"]

# ── Sub-models ───────────────────────────────────────────────────────────────

class CpuCapability(BaseModel):
    """Safe CPU information. No serial numbers. Strings limited to 160 chars."""
    model_config = {"frozen": True}
    architecture: str = "unknown"
    logical_core_count: Optional[int] = None
    physical_core_count: Optional[int] = None
    vendor: Optional[str] = None
    model_name: Optional[str] = None
    instruction_set_hints: list[str] = []
    confidence: ConfidenceLevel = "unknown"


class MemoryCapability(BaseModel):
    """Safe memory information. Non-negative values only."""
    model_config = {"frozen": True}
    total_bytes: Optional[int] = None
    available_bytes: Optional[int] = None
    availability_confidence: ConfidenceLevel = "unknown"


class StorageCapability(BaseModel):
    """Safe storage free-space info for the data volume. No path exposed."""
    model_config = {"frozen": True}
    free_bytes: Optional[int] = None
    total_bytes: Optional[int] = None
    usage_percentage: Optional[float] = None
    confidence: ConfidenceLevel = "unknown"


class DeviceCapability(BaseModel):
    """Safe accelerator/GPU description. Session-local synthetic device_id."""
    model_config = {"frozen": True}
    device_id: str                          # e.g. "gpu-0", "accelerator-0"
    device_kind: DeviceKind
    vendor: Optional[str] = None
    name: Optional[str] = None
    memory_total_bytes: Optional[int] = None
    compute_backend_hint: ComputeBackendHint = "unknown"
    detection_status: SupportState = "unknown"
    runtime_available: bool = False
    sovereign_runtime_support: SovereignSupportState = "not-yet-supported"
    confidence: ConfidenceLevel = "unknown"
    warnings: list[str] = []


class RuntimeHints(BaseModel):
    """Local inference readiness summary. Conservative by default."""
    model_config = {"frozen": True}
    cpu_execution_possible: bool = False
    accelerator_detected: bool = False
    accelerator_runtime_verified: bool = False
    model_runtime_installed: bool = False
    local_inference_ready: bool = False


class HardwareSnapshot(BaseModel):
    """
    Complete normalized hardware snapshot.
    No hostnames, serials, UUIDs, MACs, paths, or usernames.
    """
    model_config = {"frozen": True}
    snapshot_revision: int
    detected_at: str
    platform: str                           # e.g. "windows", "linux", "darwin"
    platform_version: Optional[str] = None
    cpu: CpuCapability
    memory: MemoryCapability
    storage: StorageCapability
    devices: list[DeviceCapability] = []
    runtime_hints: RuntimeHints
    resource_tier: ResourceTier = "unknown"
    warnings: list[str] = []


class HardwareRefreshResult(BaseModel):
    """Result of a hardware refresh request."""
    model_config = {"frozen": True}
    snapshot: HardwareSnapshot
    from_cache: bool = False
    refresh_duration_ms: Optional[float] = None
