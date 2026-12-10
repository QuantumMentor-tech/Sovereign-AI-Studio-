"""
Streaming generation states, transitions, limits, and snapshot models — Step 36.
Never exposes model paths, PIDs, raw stderr, or raw token IDs.
"""
from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict

__all__ = [
    "GenerationState",
    "GenerationEventType",
    "TERMINAL_STATES",
    "VALID_TRANSITIONS",
    "OUTPUT_LIMITS",
    "RETENTION_LIMITS",
    "COALESCING_LIMITS",
    "GenerationDelta",
    "GenerationSnapshot",
    "can_transition",
]

GenerationState = Literal[
    "queued",
    "preparing",
    "streaming",
    "cancelling",
    "completed",
    "cancelled",
    "failed",
    "timed-out",
]

GenerationEventType = Literal[
    "generation.created",
    "generation.preparing",
    "generation.started",
    "generation.delta",
    "generation.metrics",
    "generation.completed",
    "generation.cancelled",
    "generation.failed",
    "generation.snapshot",
    "generation.stream-reset",
]

TERMINAL_STATES: frozenset[str] = frozenset({
    "completed",
    "cancelled",
    "failed",
    "timed-out",
})

VALID_TRANSITIONS: dict[str, frozenset[str]] = {
    "queued": frozenset({"preparing", "cancelled"}),
    "preparing": frozenset({"streaming", "cancelling", "failed", "timed-out"}),
    "streaming": frozenset({"completed", "cancelling", "failed", "timed-out"}),
    "cancelling": frozenset({"cancelled"}),
    "completed": frozenset(),
    "cancelled": frozenset(),
    "failed": frozenset(),
    "timed-out": frozenset(),
}

OUTPUT_LIMITS = {
    "max_generated_tokens": 2_048,
    "max_assembled_utf8_bytes": 256 * 1024,
    "max_duration_seconds": 600,
    "max_inactivity_seconds": 120,
}

RETENTION_LIMITS = {
    "max_active_streams": 4,
    "max_retained_deltas_per_generation": 512,
    "max_retained_delta_bytes_per_generation": 1024 * 1024,
    "completed_recovery_lifetime_seconds": 300,
}

COALESCING_LIMITS = {
    "max_events_per_second": 20,
    "max_coalescing_delay_ms": 50,
    "max_delta_bytes": 4 * 1024,
}


def can_transition(current: str, target: str) -> bool:
    return target in VALID_TRANSITIONS.get(current, frozenset())


class GenerationDelta(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    text_delta: str
    character_offset: int
    generation_sequence: int


class GenerationSnapshot(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    generation_run_id: str
    session_id: str
    state: GenerationState
    assembled_text: str = ""
    latest_sequence: int = 0
    started_at: Optional[str] = None
    updated_at: str
    finish_reason: Optional[str] = None
    generated_token_count: Optional[int] = None
    time_to_first_token_ms: Optional[int] = None
    tokens_per_second: Optional[float] = None
    safe_error: Optional[str] = None
