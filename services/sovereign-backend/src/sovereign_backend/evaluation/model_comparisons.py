"""
Model-comparison record builder for Step 70 (never auto-promotes models).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.evaluation.models import ModelComparisonRequest


def build_model_comparison(
    req: ModelComparisonRequest,
    *,
    metrics: dict[str, Any],
    latency_ms: float = 12.0,
) -> dict[str, Any]:
    return {
        "comparison_id": f"mcmp-{uuid.uuid4().hex[:12]}",
        "suite_id": req.suite_id,
        "model_id": req.model_id,
        "model_revision": "rev-1",
        "provider": req.provider,
        "local_or_external": req.local_or_external,
        "prompt_stack_version": "step70-v1",
        "agent_version": "1.0.0",
        "cost": 0.0,
        "latency_ms": latency_ms,
        "metrics": metrics,
        "auto_promoted": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
