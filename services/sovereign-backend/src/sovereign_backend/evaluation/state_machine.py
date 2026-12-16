"""
Validated evaluation-run state machine for Step 70.
"""
from __future__ import annotations

from sovereign_backend.evaluation.models import EvaluationRunState

ALLOWED_TRANSITIONS: dict[EvaluationRunState, set[EvaluationRunState]] = {
    EvaluationRunState.CREATED: {EvaluationRunState.VALIDATING, EvaluationRunState.CANCELLED},
    EvaluationRunState.VALIDATING: {EvaluationRunState.PREPARING_FIXTURES, EvaluationRunState.FAILED, EvaluationRunState.CANCELLED},
    EvaluationRunState.PREPARING_FIXTURES: {EvaluationRunState.RUNNING, EvaluationRunState.FAILED, EvaluationRunState.CANCELLED},
    EvaluationRunState.RUNNING: {EvaluationRunState.SCORING, EvaluationRunState.CANCELLING, EvaluationRunState.INTERRUPTED, EvaluationRunState.FAILED},
    EvaluationRunState.SCORING: {EvaluationRunState.COMPLETED, EvaluationRunState.COMPLETED_WITH_WARNINGS, EvaluationRunState.AWAITING_HUMAN_REVIEW, EvaluationRunState.FAILED},
    EvaluationRunState.CANCELLING: {EvaluationRunState.CANCELLED},
}


def validate_run_transition(current: EvaluationRunState, target: EvaluationRunState) -> None:
    if target not in ALLOWED_TRANSITIONS.get(current, set()):
        raise ValueError(f"Invalid run transition: {current.value} -> {target.value}")
