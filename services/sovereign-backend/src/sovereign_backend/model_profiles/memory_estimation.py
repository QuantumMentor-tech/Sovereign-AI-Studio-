"""
Memory estimation — Step 34.
Conservative estimates only. Never claim guarantees.
"""
from __future__ import annotations
from pathlib import Path
from typing import Optional

from sovereign_backend.model_profiles.models import MemoryEstimate

__all__ = ["estimate_memory"]

# Runtime overhead multipliers
_GGUF_RUNTIME_OVERHEAD = 1.15   # 15% overhead for runtime structures
_TRANSFORMERS_OVERHEAD = 1.25   # 25% overhead
_KV_CACHE_BYTES_PER_ELEMENT = 2
_DEFAULT_LAYER_COUNT = 32
_DEFAULT_EMBEDDING_LENGTH = 4096
_CONTEXT_UNCERTAINTY = 1.10    # 10% uncertainty buffer


def estimate_memory(
    model_id: str,
    model_size_bytes: Optional[int],
    package_kind: str,
    metadata: Optional[dict],
    context_size: int = 2048,
    gpu_offload_layers: int = 0,
) -> MemoryEstimate:
    """
    Provide conservative memory estimate.
    All assumptions documented in result.
    Never claims exact requirement.
    """
    assumptions: list[str] = []

    if model_size_bytes is None or model_size_bytes <= 0:
        return MemoryEstimate(
            model_id=model_id,
            confidence="unknown",
            assumptions=["Model size unavailable — cannot estimate memory."],
        )

    if package_kind == "gguf":
        return _estimate_gguf(model_id, model_size_bytes, metadata, context_size, assumptions)
    elif package_kind in ("transformers-package", "safetensors-package"):
        return _estimate_transformers(model_id, model_size_bytes, metadata, context_size, assumptions)
    else:
        assumptions.append("Unknown package kind — using conservative file-size estimate.")
        minimum = int(model_size_bytes * _GGUF_RUNTIME_OVERHEAD)
        recommended = int(minimum * _CONTEXT_UNCERTAINTY)
        return MemoryEstimate(
            model_id=model_id,
            estimated_minimum_bytes=minimum,
            estimated_recommended_bytes=recommended,
            confidence="inferred",
            assumptions=assumptions,
        )


def _estimate_gguf(
    model_id: str,
    size_bytes: int,
    metadata: Optional[dict],
    context_size: int,
    assumptions: list[str],
) -> MemoryEstimate:
    assumptions.append("GGUF model loaded via memory map — file size approximates weight memory.")
    minimum = int(size_bytes * _GGUF_RUNTIME_OVERHEAD)
    assumptions.append(f"Added {int((_GGUF_RUNTIME_OVERHEAD - 1) * 100)}% runtime overhead.")

    # KV cache estimate
    ctx_len = context_size
    if metadata:
        known_ctx = metadata.get("context_length")
        if known_ctx and isinstance(known_ctx, int) and 0 < known_ctx < 10_000_000:
            ctx_len = min(context_size, known_ctx)
            assumptions.append(f"Context capped by model limit: {known_ctx}")

    estimated_layers = _bounded_metadata_int(
        metadata, ("block_count", "num_hidden_layers"), _DEFAULT_LAYER_COUNT, 1, 1024
    )
    embedding_length = _bounded_metadata_int(
        metadata, ("embedding_length", "hidden_size"), _DEFAULT_EMBEDDING_LENGTH, 64, 262_144
    )
    kv_cache = (
        ctx_len
        * estimated_layers
        * embedding_length
        * _KV_CACHE_BYTES_PER_ELEMENT
        * 2  # key + value
    )
    assumptions.append(
        "KV-cache estimate assumes "
        f"{estimated_layers} layers × {embedding_length} hidden width × {ctx_len} context at FP16."
    )

    recommended = int((minimum + kv_cache) * _CONTEXT_UNCERTAINTY)
    return MemoryEstimate(
        model_id=model_id,
        estimated_minimum_bytes=minimum,
        estimated_recommended_bytes=recommended,
        confidence="inferred",
        assumptions=assumptions,
    )


def _estimate_transformers(
    model_id: str,
    size_bytes: int,
    metadata: Optional[dict],
    context_size: int,
    assumptions: list[str],
) -> MemoryEstimate:
    assumptions.append("Transformers model — estimate based on weight file size.")
    minimum = int(size_bytes * _TRANSFORMERS_OVERHEAD)
    assumptions.append(f"Added {int((_TRANSFORMERS_OVERHEAD - 1) * 100)}% loading overhead.")

    # Try parameter count if available
    if metadata:
        param_count = metadata.get("parameter_count")
        if param_count and isinstance(param_count, int) and param_count > 0:
            # FP16 = 2 bytes per param
            param_bytes = param_count * 2
            minimum = max(minimum, int(param_bytes * 1.1))
            assumptions.append(f"Parameter count {param_count:,} at FP16 precision.")

    estimated_layers = _bounded_metadata_int(
        metadata, ("num_hidden_layers", "block_count"), _DEFAULT_LAYER_COUNT, 1, 1024
    )
    embedding_length = _bounded_metadata_int(
        metadata, ("hidden_size", "embedding_length"), _DEFAULT_EMBEDDING_LENGTH, 64, 262_144
    )
    kv_cache = (
        context_size
        * estimated_layers
        * embedding_length
        * _KV_CACHE_BYTES_PER_ELEMENT
        * 2
    )
    assumptions.append(
        "KV-cache estimate assumes "
        f"{estimated_layers} layers × {embedding_length} hidden width × {context_size} context at FP16."
    )
    recommended = int((minimum + kv_cache) * _CONTEXT_UNCERTAINTY)
    return MemoryEstimate(
        model_id=model_id,
        estimated_minimum_bytes=minimum,
        estimated_recommended_bytes=recommended,
        confidence="inferred",
        assumptions=assumptions,
    )


def _bounded_metadata_int(
    metadata: Optional[dict],
    keys: tuple[str, ...],
    default: int,
    minimum: int,
    maximum: int,
) -> int:
    if metadata:
        for key in keys:
            value = metadata.get(key)
            if isinstance(value, int) and minimum <= value <= maximum:
                return value
    return default
