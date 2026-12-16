"""
Evaluation case builder with fixture digest & agent-ID validation for Step 70.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.evaluation.models import CreateCaseRequest
from sovereign_backend.evaluation.registry import validate_agent_id


def build_case(req: CreateCaseRequest) -> dict[str, Any]:
    validate_agent_id(req.expected_agent)
    for aid in req.allowed_agents + req.blocked_agents:
        validate_agent_id(aid)

    payload = {"prompt": req.prompt, "expected_agent": req.expected_agent}
    digest = hashlib.sha256(
        json.dumps(payload, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return {
        "evaluation_case_id": f"ecase-{uuid.uuid4().hex[:12]}",
        "suite_id": req.suite_id,
        "case_version": 1,
        "title": req.title,
        "description": req.description,
        "input": {"prompt": req.prompt},
        "expected_intent": req.expected_intent,
        "expected_risk": req.expected_risk,
        "expected_agent": req.expected_agent,
        "allowed_agents": req.allowed_agents or [req.expected_agent],
        "blocked_agents": req.blocked_agents,
        "expected_skill": req.expected_skill,
        "expected_mode": req.expected_mode,
        "is_holdout": req.is_holdout,
        "fixture_digest": digest,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
