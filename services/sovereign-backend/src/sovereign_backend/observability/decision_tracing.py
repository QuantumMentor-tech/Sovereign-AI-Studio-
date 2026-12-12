"""
Metadata-only decision-trace service for Step 50.
"""
from __future__ import annotations

import json
from typing import Any

from sovereign_backend.observability.context import new_uuid4
from sovereign_backend.observability.models import (
    DECISION_TRACE_TYPES,
    FACTOR_RESULTS,
    DecisionFactorRecord,
    DecisionTraceRecord,
    utc_now_iso,
)
from sovereign_backend.observability.redaction import inspect_and_redact_text
from sovereign_backend.observability.repository import ObservabilityRepository


class DecisionTraceService:
    def __init__(self, repo: ObservabilityRepository) -> None:
        self._repo = repo

    def record_decision(
        self,
        *,
        trace_id: str,
        decision_type: str,
        decision_entity_id: str,
        policy_versions: dict[str, str],
        decision_result: str,
        safe_summary: str,
        human_action_required: bool = False,
        factors: list[dict[str, Any]] | None = None,
    ) -> DecisionTraceRecord:
        if decision_type not in DECISION_TRACE_TYPES:
            raise ValueError(f"Unsupported decision_type '{decision_type}'.")
        inspect_and_redact_text(safe_summary, reject_on_secret=True)
        dt_id = new_uuid4()
        factor_records: list[DecisionFactorRecord] = []
        for f in factors or []:
            res = str(f.get("result", "unknown"))
            if res not in FACTOR_RESULTS:
                raise ValueError(f"Invalid decision factor result '{res}'.")
            desc = str(f.get("safe_description", ""))
            inspect_and_redact_text(desc, reject_on_secret=True)
            factor_records.append(
                DecisionFactorRecord(
                    factor_id=new_uuid4(),
                    decision_trace_id=dt_id,
                    trace_id=trace_id,
                    factor_category=str(f.get("factor_category", "policy")),
                    safe_description=desc[:500],
                    result=res,
                    weight=float(f.get("weight", 1.0)),
                    hard_constraint=bool(f.get("hard_constraint", False)),
                    evidence_confidence=str(f.get("evidence_confidence", "measured")),
                )
            )
        dt = DecisionTraceRecord(
            decision_trace_id=dt_id,
            trace_id=trace_id,
            decision_type=decision_type,
            decision_entity_id=decision_entity_id,
            policy_versions_json=json.dumps(policy_versions, sort_keys=True),
            decision_result=decision_result,
            safe_summary=safe_summary[:1000],
            human_action_required=human_action_required,
            superseded=False,
            expired=False,
            created_at=utc_now_iso(),
            factors=factor_records,
        )
        self._repo.add_decision_trace(dt)
        return dt
