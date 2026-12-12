"""
Metadata-only security audit event recorder for Step 50.
"""
from __future__ import annotations

from sovereign_backend.observability.context import new_uuid4
from sovereign_backend.observability.models import (
    ACTOR_KINDS,
    SecurityAuditEventRecord,
    utc_now_iso,
)
from sovereign_backend.observability.redaction import inspect_and_redact_text
from sovereign_backend.observability.repository import ObservabilityRepository


class SecurityAuditRecorder:
    def __init__(self, repo: ObservabilityRepository) -> None:
        self._repo = repo

    def record(
        self,
        *,
        action_kind: str,
        actor_kind: str,
        entity_kind: str,
        entity_id: str,
        outcome: str,
        safe_reason_code: str,
        trace_id: str | None = None,
    ) -> SecurityAuditEventRecord:
        if actor_kind not in ACTOR_KINDS:
            raise ValueError(f"Unsupported actor_kind '{actor_kind}'.")
        inspect_and_redact_text(safe_reason_code, reject_on_secret=True)
        now = utc_now_iso()
        ev = SecurityAuditEventRecord(
            audit_event_id=new_uuid4(),
            trace_id=trace_id,
            action_kind=action_kind,
            actor_kind=actor_kind,
            entity_kind=entity_kind,
            entity_id=entity_id,
            outcome=outcome,
            safe_reason_code=safe_reason_code[:120],
            occurred_at=now,
            recorded_at=now,
        )
        self._repo.append_audit_event(ev)
        return ev
