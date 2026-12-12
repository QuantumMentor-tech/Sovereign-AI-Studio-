"""
Approved fallback route selection for Step 49.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sovereign_backend.execution.models import MAX_FALLBACK_TRANSITIONS_PER_STEP


@dataclass(frozen=True)
class FallbackTarget:
    target_kind: str
    target_id: str
    provider_id: str | None
    model_id: str | None
    approved: bool


def select_next_fallback(
    *,
    selection_decision: Any,
    tried_targets: set[tuple[str, str]],
    current_fallback_count: int,
    external_fallback_approved: bool,
) -> FallbackTarget | None:
    """Return the next approved fallback candidate if within bounds."""
    if current_fallback_count >= MAX_FALLBACK_TRANSITIONS_PER_STEP:
        return None

    fallback_route = getattr(selection_decision, "fallback_route", None) or []
    candidates = getattr(selection_decision, "candidates", None) or []
    candidate_by_id = {getattr(c, "candidate_id", ""): c for c in candidates}

    for entry in fallback_route:
        target_kind = getattr(entry, "target_kind", None) or (entry.get("target_kind") if isinstance(entry, dict) else None)
        target_id = getattr(entry, "target_id", None) or (entry.get("target_id") if isinstance(entry, dict) else None)
        candidate_id = getattr(entry, "candidate_id", None) or (entry.get("candidate_id") if isinstance(entry, dict) else None)
        if not target_kind or not target_id:
            cand = candidate_by_id.get(candidate_id or "")
            if cand is not None:
                target_kind = getattr(cand, "target_kind", None)
                target_id = getattr(cand, "target_id", None)
        if not target_kind or not target_id:
            continue
        if (target_kind, target_id) in tried_targets:
            continue
        if target_kind == "external-provider" and not external_fallback_approved:
            continue
        provider_id = getattr(entry, "provider_id", None) if not isinstance(entry, dict) else entry.get("provider_id")
        model_id = getattr(entry, "model_id", None) if not isinstance(entry, dict) else entry.get("model_id")
        return FallbackTarget(
            target_kind=target_kind,
            target_id=target_id,
            provider_id=provider_id,
            model_id=model_id,
            approved=True,
        )
    return None
