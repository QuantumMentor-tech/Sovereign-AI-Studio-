"""
Event envelope and payload models — Step 23.
Strict Pydantic models. No secrets. No handler names. No raw tracebacks.
"""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field

__all__ = [
    "EventType", "ProgressPayload", "StateChangedPayload", "JobCompletedPayload",
    "JobFailedPayload", "JobCancelledPayload", "StreamResetPayload", "JobEventEnvelope",
    "new_event_id", "BackendSessionId",
]

EventType = Literal[
    "job.created",
    "job.state.changed",
    "job.progress",
    "job.completed",
    "job.failed",
    "job.cancelled",
    "stream.reset",
]


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ProgressPayload(BaseModel):
    model_config = {"extra": "forbid"}
    sequence: int = Field(ge=1)
    stage: str = Field(max_length=64)
    message: str = Field(max_length=256)
    completed_units: int | None = Field(default=None, ge=0)
    total_units: int | None = Field(default=None, ge=1)
    percentage: float | None = Field(default=None, ge=0.0, le=100.0)


class StateChangedPayload(BaseModel):
    model_config = {"extra": "forbid"}
    old_state: str
    new_state: str


class JobCompletedPayload(BaseModel):
    model_config = {"extra": "forbid"}
    # Safe result summary — no raw sensitive data
    result_status: str = "succeeded"


class JobFailedPayload(BaseModel):
    model_config = {"extra": "forbid"}
    state: str  # "failed" or "timed-out"
    error_code: str
    error_message: str


class JobCancelledPayload(BaseModel):
    model_config = {"extra": "forbid"}
    cancelled_from: str  # "queued" or "running"


class StreamResetPayload(BaseModel):
    model_config = {"extra": "forbid"}
    reason: str = "session_changed"


class JobEventEnvelope(BaseModel):
    model_config = {"extra": "forbid"}
    event_id: int
    event_type: EventType
    backend_session_id: str
    job_id: str | None = None
    job_revision: int | None = None
    occurred_at: str = Field(default_factory=_now_iso)
    payload: dict[str, Any] = Field(default_factory=dict)


class BackendSessionId:
    """Generates a unique opaque session ID per backend startup."""
    _current: str = str(uuid.uuid4())

    @classmethod
    def get(cls) -> str:
        return cls._current

    @classmethod
    def reset(cls) -> None:
        cls._current = str(uuid.uuid4())


def new_event_id() -> int:
    """Return the next monotonic event ID. Managed by EventBroker."""
    raise NotImplementedError("Use EventBroker.publish()")
