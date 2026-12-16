"""
Experiment plan builder for Step 69 (never claims significance without validated data).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.marketing_agent.models import CreateExperimentPlanRequest


def build_experiment_plan(req: CreateExperimentPlanRequest) -> dict[str, Any]:
    return {
        "experiment_plan_id": f"mexp-{uuid.uuid4().hex[:12]}",
        "project_id": req.project_id,
        "hypothesis": req.hypothesis,
        "primary_metric": req.primary_metric,
        "guardrail_metrics": req.guardrail_metrics,
        "status": "draft",
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
