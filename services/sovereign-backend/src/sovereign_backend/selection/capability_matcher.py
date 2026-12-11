"""
Capability matching for Step 47.
Future capabilities never satisfy mandatory requirements.
"""
from __future__ import annotations

from sovereign_backend.selection.models import CapabilityMatchState


def evaluate_capability_match(
    *,
    required_capabilities: list[str],
    available_capabilities: set[str],
    future_only_capabilities: set[str] = frozenset(),  # type: ignore[assignment]
) -> tuple[CapabilityMatchState, list[str]]:
    if not required_capabilities:
        return "matched", []

    missing: list[str] = []
    for cap in required_capabilities:
        if cap in future_only_capabilities or cap not in available_capabilities:
            missing.append(cap)

    if not missing:
        return "matched", []
    if len(missing) < len(required_capabilities):
        return "partially-matched", missing
    return "not-matched", missing
