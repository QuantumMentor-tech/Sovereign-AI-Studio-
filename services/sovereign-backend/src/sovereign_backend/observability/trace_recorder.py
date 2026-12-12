"""
Trace root and monotonic append-only event recorder for Step 50.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.observability.context import new_uuid4
from sovereign_backend.observability.event_registry import validate_event_envelope
from sovereign_backend.observability.models import (
    ObservabilityEventRecord,
    TraceRootRecord,
    utc_now_iso,
)
from sovereign_backend.observability.redaction import inspect_and_redact_text, reject_forbidden_keys
from sovereign_backend.observability.repository import ObservabilityRepository


class TraceRecorder:
    def __init__(self, repo: ObservabilityRepository) -> None:
        self._repo = repo

    def create_trace_root(
        self,
        *,
        task_request_id: str,
        safe_title: str,
        project_id: str | None = None,
        workspace_id: str | None = None,
        intent_category: str | None = None,
        route_type: str | None = None,
        status: str = "created",
    ) -> TraceRootRecord:
        inspect_and_redact_text(safe_title, reject_on_secret=True)
        now = utc_now_iso()
        root = TraceRootRecord(
            trace_id=new_uuid4(),
            task_request_id=task_request_id,
            project_id=project_id,
            workspace_id=workspace_id,
            safe_title=safe_title[:200],
            intent_category=intent_category,
            route_type=route_type,
            status=status,
            first_event_at=now,
            last_event_at=now,
            event_count=0,
            span_count=0,
            warning_count=0,
            revision=1,
            created_at=now,
            updated_at=now,
        )
        self._repo.create_trace_root(root)
        return root

    def record_event(
        self,
        *,
        trace_id: str,
        correlation_id: str,
        event_category: str,
        event_type: str,
        severity: str,
        safe_summary: str,
        attributes: dict[str, Any] | None = None,
        span_id: str | None = None,
        parent_span_id: str | None = None,
        causation_event_id: str | None = None,
        entity_kind: str | None = None,
        entity_id: str | None = None,
        occurred_at: str | None = None,
    ) -> ObservabilityEventRecord:
        attrs = dict(attributes or {})
        inspect_and_redact_text(safe_summary, reject_on_secret=True)
        reject_forbidden_keys(attrs)
        clean_summary, attrs_json = validate_event_envelope(
            event_category=event_category,
            severity=severity,
            safe_summary=safe_summary,
            attributes=attrs,
        )
        now = utc_now_iso()
        ev = ObservabilityEventRecord(
            event_id=new_uuid4(),
            trace_id=trace_id,
            span_id=span_id,
            parent_span_id=parent_span_id,
            correlation_id=correlation_id,
            causation_event_id=causation_event_id,
            event_category=event_category,
            event_type=event_type,
            severity=severity,
            entity_kind=entity_kind,
            entity_id=entity_id,
            safe_summary=clean_summary,
            safe_attributes_json=attrs_json,
            occurred_at=occurred_at or now,
            recorded_at=now,
            sequence_number=0,
        )
        self._repo.append_event(ev)
        return ev
