"""
Local resource-fit evaluator (Step 47).
"""
from __future__ import annotations

from sovereign_backend.selection.models import ResourceFitState


def evaluate_local_resource_fit(
    *,
    estimated_memory_bytes: int | None,
    available_memory_bytes: int | None,
    compatibility_status: str = "compatible",
) -> tuple[ResourceFitState, str | None]:
    if compatibility_status == "incompatible":
        return "blocked", "Profile compatibility is incompatible."
    if estimated_memory_bytes is not None and available_memory_bytes is not None:
        if estimated_memory_bytes > available_memory_bytes:
            return "blocked", "Estimated memory exceeds available memory."
        if estimated_memory_bytes > int(available_memory_bytes * 0.85):
            return "warning", "Estimated memory exceeds 85% of available memory."
        return "safe", None
    if compatibility_status == "compatible":
        return "safe", None
    return "unknown", "Memory measurement unavailable; conservative check applied."
