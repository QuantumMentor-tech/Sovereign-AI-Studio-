"""
Opaque UUIDv4 trace, span, and correlation context propagation.
Never derives IDs from user data, timestamps, project names, or hardware info.
"""
from __future__ import annotations

import uuid
from contextvars import ContextVar
from dataclasses import dataclass

_CURRENT_CONTEXT: ContextVar[ObservabilityContext | None] = ContextVar(
    "sovereign_observability_context", default=None
)


def new_uuid4() -> str:
    return str(uuid.uuid4())


@dataclass(frozen=True)
class ObservabilityContext:
    trace_id: str
    correlation_id: str
    span_id: str | None = None
    causation_event_id: str | None = None


def get_current_context() -> ObservabilityContext | None:
    return _CURRENT_CONTEXT.get()


def set_current_context(ctx: ObservabilityContext | None) -> object:
    return _CURRENT_CONTEXT.set(ctx)


def reset_current_context(token: object) -> None:
    _CURRENT_CONTEXT.reset(token)  # type: ignore[arg-type]
