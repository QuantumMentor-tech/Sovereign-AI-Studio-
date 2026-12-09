"""
Profile validation — Step 34.
Validates profiles against hard limits, adapter capability, and hardware advisory.
"""
from __future__ import annotations
import os
from typing import Optional

from sovereign_backend.model_profiles.models import (
    ProfileCreate, ProfileUpdate, ProfileCompatibilityResult,
    ProfileCompatibilityState,
)

__all__ = ["validate_profile_create", "evaluate_compatibility"]

# Hard limits (from models.py constants)
_MIN_CTX, _MAX_CTX = 256, 131_072
_MIN_THREADS, _MAX_THREADS = 1, 256
_MIN_BATCH, _MAX_BATCH = 1, 4_096
_MIN_GPU, _MAX_GPU = 0, 1_024
_MIN_TIMEOUT, _MAX_TIMEOUT = 10, 600


def validate_profile_create(profile: ProfileCreate) -> list[str]:
    """Return list of validation error messages. Empty = valid."""
    errors: list[str] = []
    name = profile.name.strip()
    if not name:
        errors.append("Profile name must not be empty.")
    if len(name) > 100:
        errors.append("Profile name must not exceed 100 characters.")
    if profile.description and len(profile.description) > 2000:
        errors.append("Description must not exceed 2000 characters.")
    if not (_MIN_CTX <= profile.context_size <= _MAX_CTX):
        errors.append(f"Context size must be {_MIN_CTX}–{_MAX_CTX}.")
    if not (_MIN_THREADS <= profile.cpu_threads <= _MAX_THREADS):
        errors.append(f"CPU threads must be {_MIN_THREADS}–{_MAX_THREADS}.")
    if not (_MIN_BATCH <= profile.batch_size <= _MAX_BATCH):
        errors.append(f"Batch size must be {_MIN_BATCH}–{_MAX_BATCH}.")
    if not (_MIN_GPU <= profile.gpu_offload_layers <= _MAX_GPU):
        errors.append(f"GPU offload layers must be {_MIN_GPU}–{_MAX_GPU}.")
    if not (_MIN_TIMEOUT <= profile.execution_timeout_seconds <= _MAX_TIMEOUT):
        errors.append(f"Execution timeout must be {_MIN_TIMEOUT}–{_MAX_TIMEOUT} seconds.")
    if profile.compute_mode not in ("cpu", "automatic", "accelerator-preferred"):
        errors.append("Invalid compute mode.")
    return errors


def evaluate_compatibility(
    profile_id: str,
    model_id: str,
    profile: dict,
    model_metadata: Optional[dict],
    model_source_available: bool,
    hardware_snapshot: Optional[dict],
    adapter_state: Optional[str],
) -> ProfileCompatibilityResult:
    """
    Evaluate profile compatibility.
    Returns conservative result with explanatory warnings.
    """
    warnings: list[str] = []
    reasons: list[str] = []

    # Source availability
    if not model_source_available:
        return ProfileCompatibilityResult(
            profile_id=profile_id,
            model_id=model_id,
            compatibility_state="incompatible",
            warnings=["Model source file not found."],
            reasons=["source_missing"],
        )

    # Adapter availability
    if adapter_state is None or adapter_state == "unknown":
        warnings.append("Runtime adapter availability has not been verified.")
        reasons.append("adapter_state_unknown")
    if adapter_state and adapter_state not in ("supported", "unknown"):
        return ProfileCompatibilityResult(
            profile_id=profile_id,
            model_id=model_id,
            compatibility_state="incompatible",
            warnings=[f"Runtime adapter is {adapter_state}."],
            reasons=["adapter_unavailable"],
        )

    # Context size vs model limit
    ctx = profile.get("context_size", 2048)
    model_ctx = None
    if model_metadata:
        model_ctx = model_metadata.get("context_length")

    if model_ctx and isinstance(model_ctx, int) and ctx > model_ctx:
        warnings.append(f"Requested context size ({ctx}) exceeds model maximum ({model_ctx}).")
        reasons.append("context_exceeds_model_limit")

    # Memory check
    hw = hardware_snapshot or {}
    mem = hw.get("memory", {}) if hw else {}
    avail_mem = mem.get("available_bytes") if isinstance(mem, dict) else None

    model_size = model_metadata.get("size_bytes") if model_metadata else None
    if avail_mem and model_size:
        overhead = int(model_size * 1.25)
        if overhead > avail_mem * 0.95:
            warnings.append("Context size may exceed available memory.")
            reasons.append("memory_pressure")

    # GPU offload without accelerator
    gpu_layers = profile.get("gpu_offload_layers", 0)
    compute_mode = profile.get("compute_mode", "automatic")
    adapter_id = profile.get("runtime_adapter_id")
    if adapter_id == "transformers" and gpu_layers > 0:
        return ProfileCompatibilityResult(
            profile_id=profile_id,
            model_id=model_id,
            compatibility_state="incompatible",
            warnings=["Transformers profiles do not support layer-based GPU offload."],
            reasons=["transformers_gpu_layers_unsupported"],
        )
    if adapter_id == "transformers" and profile.get("memory_lock_enabled", False):
        return ProfileCompatibilityResult(
            profile_id=profile_id,
            model_id=model_id,
            compatibility_state="incompatible",
            warnings=["Transformers profiles do not support memory locking."],
            reasons=["transformers_memory_lock_unsupported"],
        )
    if adapter_id == "transformers" and not profile.get("memory_map_enabled", True):
        warnings.append("Safetensors memory mapping cannot be disabled for Transformers profiles.")
        reasons.append("transformers_memory_map_required")
    if adapter_id == "transformers":
        warnings.append("Batch size does not affect single-prompt Transformers execution.")
        reasons.append("transformers_batch_size_not_applicable")
    if gpu_layers > 0 and compute_mode == "accelerator-preferred":
        devices = hw.get("devices", []) if hw else []
        has_gpu = any(
            d.get("detection_status") == "detected"
            for d in devices
        )
        if not has_gpu:
            warnings.append("GPU offload requested but no accelerator detected.")
            reasons.append("gpu_offload_without_accelerator")

    # CPU thread count vs logical cores
    threads = profile.get("cpu_threads", 4)
    logical_cores = None
    cpu_info = hw.get("cpu", {}) if hw else {}
    if isinstance(cpu_info, dict):
        logical_cores = cpu_info.get("logical_core_count")
    if logical_cores and threads > logical_cores:
        warnings.append(f"CPU threads ({threads}) exceeds logical cores ({logical_cores}).")
        reasons.append("threads_exceed_cores")

    state: ProfileCompatibilityState = "unknown" if "adapter_state_unknown" in reasons else "compatible"
    if reasons:
        state = "unknown" if "adapter_state_unknown" in reasons else "compatible-with-warning"
    if "adapter_unavailable" in reasons or "source_missing" in reasons:
        state = "incompatible"

    return ProfileCompatibilityResult(
        profile_id=profile_id,
        model_id=model_id,
        compatibility_state=state,
        warnings=warnings[:10],
        reasons=reasons,
    )
