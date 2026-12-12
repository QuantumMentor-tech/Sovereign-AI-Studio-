"""
Execution run and step state-machine validation for Step 49.
"""
from __future__ import annotations

RUN_TERMINAL_STATES: frozenset[str] = frozenset({
    "cancelled",
    "completed",
    "failed",
    "rolled-back",
})

STEP_TERMINAL_STATES: frozenset[str] = frozenset({
    "completed",
    "failed",
    "cancelled",
    "skipped",
    "rolled-back",
})

_RUN_TRANSITIONS: dict[str, frozenset[str]] = {
    "queued": frozenset({"validating", "cancelling", "cancelled", "failed"}),
    "validating": frozenset({"running", "paused-for-human", "cancelling", "cancelled", "failed"}),
    "running": frozenset({"paused-for-human", "cancelling", "cancelled", "completed", "failed", "interrupted"}),
    "paused-for-human": frozenset({"running", "cancelling", "cancelled", "failed", "interrupted", "rolled-back"}),
    "cancelling": frozenset({"cancelled", "failed", "interrupted"}),
    "interrupted": frozenset({"running", "cancelled", "rolled-back", "failed"}),
    "completed": frozenset({"rolled-back"}),
    "failed": frozenset({"rolled-back"}),
    "cancelled": frozenset({"rolled-back"}),
    "rolled-back": frozenset(),
}

_STEP_TRANSITIONS: dict[str, frozenset[str]] = {
    "pending": frozenset({"ready", "waiting-human", "skipped", "cancelled", "failed", "rolled-back"}),
    "ready": frozenset({"running", "waiting-human", "cancelled", "failed", "skipped", "rolled-back"}),
    "running": frozenset({"retrying", "falling-back", "waiting-human", "completed", "failed", "cancelled", "rolled-back"}),
    "retrying": frozenset({"running", "falling-back", "failed", "cancelled", "rolled-back"}),
    "falling-back": frozenset({"running", "failed", "cancelled", "rolled-back"}),
    "waiting-human": frozenset({"running", "completed", "failed", "cancelled", "rolled-back"}),
    "completed": frozenset({"rolled-back"}),
    "failed": frozenset({"rolled-back"}),
    "cancelled": frozenset({"rolled-back"}),
    "skipped": frozenset({"rolled-back"}),
    "rolled-back": frozenset(),
}


def validate_run_transition(current: str, target: str) -> None:
    if current == target:
        return
    allowed = _RUN_TRANSITIONS.get(current, frozenset())
    if target not in allowed:
        raise ValueError(f"Invalid execution run transition: '{current}' -> '{target}'.")


def validate_step_transition(current: str, target: str) -> None:
    if current == target:
        return
    allowed = _STEP_TRANSITIONS.get(current, frozenset())
    if target not in allowed:
        raise ValueError(f"Invalid execution step transition: '{current}' -> '{target}'.")
