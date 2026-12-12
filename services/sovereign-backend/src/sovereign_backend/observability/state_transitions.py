"""
Authoritative state-transition recorder with integrity & actor validation for Step 50.
"""
from __future__ import annotations

from sovereign_backend.observability.context import new_uuid4
from sovereign_backend.observability.models import (
    ACTOR_KINDS,
    StateTransitionRecord,
    utc_now_iso,
)
from sovereign_backend.observability.redaction import inspect_and_redact_text
from sovereign_backend.observability.repository import ObservabilityRepository


class StateTransitionRecorder:
    def __init__(self, repo: ObservabilityRepository) -> None:
        self._repo = repo

    def record_transition(
        self,
        *,
        trace_id: str,
        entity_kind: str,
        entity_id: str,
        from_state: str,
        to_state: str,
        transition_reason_code: str,
        actor_kind: str,
        occurred_at: str | None = None,
    ) -> StateTransitionRecord:
        if actor_kind not in ACTOR_KINDS:
            raise ValueError(f"Unsupported actor_kind '{actor_kind}'.")
        inspect_and_redact_text(transition_reason_code, reject_on_secret=True)
        tr = StateTransitionRecord(
            transition_id=new_uuid4(),
            trace_id=trace_id,
            entity_kind=entity_kind,
            entity_id=entity_id,
            from_state=from_state,
            to_state=to_state,
            transition_reason_code=transition_reason_code[:120],
            actor_kind=actor_kind,
            occurred_at=occurred_at or utc_now_iso(),
            sequence_number=0,
        )
        self._repo.append_state_transition(tr)
        return tr
