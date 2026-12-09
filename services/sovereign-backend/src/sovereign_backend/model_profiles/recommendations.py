"""
Hardware-aware profile recommendations — Step 34.
Advisory only. Never auto-applied. No hardware fingerprint.
"""
from __future__ import annotations
import json
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.model_profiles.models import ProfileRecommendation

__all__ = ["generate_recommendation", "RECOMMENDATION_TTL_HOURS"]

RECOMMENDATION_TTL_HOURS = 24


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _expires_at() -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=RECOMMENDATION_TTL_HOURS)).isoformat()


def generate_recommendation(
    model_id: str,
    model_size_bytes: Optional[int],
    package_kind: str,
    metadata: Optional[dict],
    hardware_snapshot: Optional[dict],
) -> ProfileRecommendation:
    """
    Generate advisory recommendation based on hardware snapshot.
    Advisory only. User must approve before applying.
    No hardware fingerprint is created.
    """
    warnings: list[str] = []
    reasons: list[str] = []
    rec_id = str(uuid.uuid4())

    hw = hardware_snapshot or {}
    mem = hw.get("memory", {}) if hw else {}
    total_mem = mem.get("total_bytes") if isinstance(mem, dict) else None
    avail_mem = mem.get("available_bytes") if isinstance(mem, dict) else None
    cpu_info = hw.get("cpu", {}) if hw else {}
    logical_cores = cpu_info.get("logical_core_count") if isinstance(cpu_info, dict) else None
    resource_tier = hw.get("resource_tier", "unknown") if hw else "unknown"
    devices = hw.get("devices", []) if hw else []

    has_gpu = any(d.get("detection_status") == "detected" for d in devices)
    gpu_hint = "cpu"
    if has_gpu:
        for d in devices:
            hint = d.get("compute_backend_hint", "")
            if hint in ("cuda", "metal", "rocm"):
                gpu_hint = hint
                break

    # Compute mode
    if has_gpu and gpu_hint != "cpu":
        suggested_compute_mode = "accelerator-preferred"
        reasons.append(f"GPU detected with {gpu_hint} hint.")
    else:
        suggested_compute_mode = "cpu"
        reasons.append("No GPU accelerator detected — using CPU mode.")

    # CPU threads
    suggested_threads = 4
    if logical_cores:
        # Use ~half the logical cores to leave headroom
        suggested_threads = max(1, min(logical_cores // 2, _MAX_THREADS))
        reasons.append(f"Using half of {logical_cores} logical cores.")

    # Context size recommendation
    suggested_context = 2048
    model_ctx = metadata.get("context_length") if metadata else None
    if model_ctx and isinstance(model_ctx, int) and model_ctx > 0:
        # Use model max unless memory suggests otherwise
        suggested_context = min(model_ctx, 4096)
        reasons.append(f"Context limited to 4096 or model max ({model_ctx}).")
    else:
        reasons.append("Model context length unknown — using safe default 2048.")

    # Adjust context for memory
    if total_mem and model_size_bytes:
        overhead = int(model_size_bytes * 1.25)
        remaining = total_mem - overhead
        if remaining < 0:
            warnings.append("Model may not fit in total memory.")
        elif remaining < 512 * 1024 * 1024:  # Less than 512 MiB for context
            suggested_context = min(suggested_context, 1024)
            warnings.append("Reduced context due to limited remaining memory.")

    # Resource tier guidance
    if resource_tier == "constrained":
        suggested_context = min(suggested_context, 1024)
        suggested_threads = min(suggested_threads, 4)
        warnings.append("Constrained memory — conservative settings recommended.")
    elif resource_tier == "high-capacity":
        suggested_context = min(suggested_context, 8192)
        reasons.append("High-capacity memory allows larger context.")

    # Batch size
    suggested_batch = 512
    if resource_tier == "constrained":
        suggested_batch = 128

    # GPU offload layers
    suggested_gpu_layers = 0
    if has_gpu and model_size_bytes:
        # Conservative: suggest 0 unless GPU memory is known and sufficient
        dev_mem = None
        for d in devices:
            if d.get("memory_total_bytes"):
                dev_mem = d["memory_total_bytes"]
                break
        if dev_mem and dev_mem > model_size_bytes:
            suggested_gpu_layers = 20  # Conservative default
            reasons.append("GPU memory appears sufficient for partial offload.")
        else:
            reasons.append("GPU memory unknown or insufficient — no offload suggested.")

    memory_map = True
    reasons.append("Memory mapping enabled for efficient GGUF loading.")

    rec = ProfileRecommendation(
        recommendation_id=rec_id,
        model_id=model_id,
        resource_tier=resource_tier,
        suggested_compute_mode=suggested_compute_mode,
        suggested_context_size=suggested_context,
        suggested_cpu_threads=suggested_threads,
        suggested_batch_size=suggested_batch,
        suggested_gpu_offload_layers=suggested_gpu_layers,
        memory_map_recommended=memory_map,
        warnings=warnings[:10],
        reasons=reasons[:10],
        confidence="inferred",
        expires_at=_expires_at(),
    )
    return rec


_MAX_THREADS = 256
