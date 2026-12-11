"""
Bounded ordered fallback route planner (Step 47).
- Maximum 4 targets, no duplicate target bindings, no cycles.
- External fallback explicitly requires Step 48 approval.
- Never falls back automatically on non-fallback failures (secret block, budget hard limit, etc.).
"""
from __future__ import annotations

from datetime import datetime, timezone
import uuid

from sovereign_backend.selection.models import (
    APPROVED_FALLBACK_TRIGGERS,
    FallbackRouteRecord,
    FallbackRouteTargetRecord,
    MAX_FALLBACK_TARGETS,
    NON_FALLBACK_FAILURES,
    SelectionCandidateRecord,
)


def build_fallback_route(
    *,
    selection_decision_id: str,
    eligible_candidates: list[SelectionCandidateRecord],
) -> FallbackRouteRecord:
    now = datetime.now(timezone.utc).isoformat()
    route_id = f"froute-{uuid.uuid4().hex}"

    # Sort descending by score, deduplicate by execution_target_id, cap at 4
    ordered = sorted(eligible_candidates, key=lambda c: c.score, reverse=True)
    seen_targets: set[str] = set()
    targets: list[FallbackRouteTargetRecord] = []

    for cand in ordered:
        if cand.execution_target_id in seen_targets:
            continue
        seen_targets.add(cand.execution_target_id)
        pos = len(targets) + 1
        is_external = cand.execution_target_kind == "external-provider-model"
        targets.append(
            FallbackRouteTargetRecord(
                fallback_target_id=f"ftgt-{uuid.uuid4().hex}",
                fallback_route_id=route_id,
                position=pos,
                candidate_id=cand.candidate_id,
                execution_target_kind=cand.execution_target_kind,
                execution_target_id=cand.execution_target_id,
                target_display_name=cand.display_name or cand.execution_target_id,
                confidence=cand.confidence,
                triggers=list(APPROVED_FALLBACK_TRIGGERS[:5]),
                requires_step48_approval=is_external,
                privacy_implication=cand.privacy_fit,
                cost_implication=cand.cost_fit,
            )
        )
        if len(targets) >= MAX_FALLBACK_TARGETS:
            break

    if not targets:
        route_conf = "low"
        coverage = "none"
        uncovered = list(APPROVED_FALLBACK_TRIGGERS) + list(NON_FALLBACK_FAILURES[:3])
    elif len(targets) == 1:
        route_conf = targets[0].confidence
        coverage = "primary-only"
        uncovered = ["no-secondary-target-for-target-unavailable"]
    else:
        route_conf = targets[0].confidence
        coverage = "primary-with-fallback"
        uncovered = list(NON_FALLBACK_FAILURES[:3])

    return FallbackRouteRecord(
        fallback_route_id=route_id,
        selection_decision_id=selection_decision_id,
        route_confidence=route_conf,  # type: ignore[arg-type]
        route_coverage=coverage,
        target_count=len(targets),
        uncovered_conditions=uncovered,
        status="active" if targets else "empty",
        revision=1,
        created_at=now,
        updated_at=now,
        targets=targets,
    )
