"""
Tool invocation lifecycle state machine for Step 51.
"""
from __future__ import annotations

TERMINAL_INVOCATION_STATES: frozenset[str] = frozenset({
    "rejected",
    "cancelled",
    "succeeded",
    "failed",
    "timed-out",
})

_TRANSITIONS: dict[str, frozenset[str]] = {
    "created": frozenset({"validating"}),
    "validating": frozenset({"authorized", "rejected"}),
    "authorized": frozenset({"queued"}),
    "queued": frozenset({"running", "cancelled"}),
    "running": frozenset({"succeeded", "failed", "timed-out", "cancelling"}),
    "cancelling": frozenset({"cancelled"}),
    "rejected": frozenset(),
    "cancelled": frozenset(),
    "succeeded": frozenset(),
    "failed": frozenset(),
    "timed-out": frozenset(),
}


def validate_invocation_transition(current: str, target: str) -> None:
    allowed = _TRANSITIONS.get(current, frozenset())
    if target not in allowed:
        raise ValueError(f"Invalid tool invocation transition: '{current}' -> '{target}'.")
