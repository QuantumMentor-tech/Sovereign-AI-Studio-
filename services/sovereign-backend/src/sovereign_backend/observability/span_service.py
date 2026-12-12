"""
Bounded span lifecycle service for Step 50.
"""
from __future__ import annotations

from sovereign_backend.observability.context import new_uuid4
from sovereign_backend.observability.models import (
    SPAN_KINDS,
    SPAN_TERMINAL_STATES,
    TraceSpanRecord,
    utc_now_iso,
)
from sovereign_backend.observability.repository import ObservabilityRepository


class SpanService:
    def __init__(self, repo: ObservabilityRepository) -> None:
        self._repo = repo

    def start_span(
        self,
        *,
        trace_id: str,
        span_kind: str,
        parent_span_id: str | None = None,
        entity_kind: str | None = None,
        entity_id: str | None = None,
    ) -> TraceSpanRecord:
        if span_kind not in SPAN_KINDS:
            raise ValueError(f"Unsupported span_kind '{span_kind}'.")
        now = utc_now_iso()
        span = TraceSpanRecord(
            span_id=new_uuid4(),
            trace_id=trace_id,
            parent_span_id=parent_span_id,
            span_kind=span_kind,
            entity_kind=entity_kind,
            entity_id=entity_id,
            state="started",
            started_at=now,
            completed_at=None,
            duration_ms=None,
            failure_code=None,
            created_at=now,
        )
        self._repo.create_span(span)
        return span

    def finish_span(
        self,
        span_id: str,
        *,
        state: str,
        duration_ms: int = 0,
        failure_code: str | None = None,
    ) -> None:
        if state not in SPAN_TERMINAL_STATES:
            raise ValueError(f"Invalid terminal span state '{state}'.")
        self._repo.finish_span(
            span_id,
            state=state,
            completed_at=utc_now_iso(),
            duration_ms=max(0, duration_ms),
            failure_code=failure_code,
        )
