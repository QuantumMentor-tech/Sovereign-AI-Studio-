"""
Optional accelerator memory observer — Step 37.
Uses only already-loaded trusted runtime APIs or runtime-reported metrics.
Never polls arbitrary driver APIs, never uses GPU UUIDs, never fails benchmark.
"""
from __future__ import annotations
import sys
from typing import Optional

from sovereign_backend.benchmarking.models import MetricConfidence

__all__ = ["observe_accelerator_memory_bytes"]


def observe_accelerator_memory_bytes(
    runtime_reported_bytes: Optional[int] = None,
) -> tuple[Optional[int], MetricConfidence, Optional[str]]:
    """Return (bytes, confidence, warning) for accelerator peak memory."""
    if runtime_reported_bytes is not None and runtime_reported_bytes > 0:
        return int(runtime_reported_bytes), "runtime-reported", None

    torch_mod = sys.modules.get("torch")
    if torch_mod is not None:
        try:
            cuda = getattr(torch_mod, "cuda", None)
            if cuda is not None and cuda.is_available():
                allocated = int(cuda.max_memory_allocated())
                if allocated > 0:
                    return allocated, "runtime-reported", None
        except Exception:
            pass

    return None, "unavailable", None
