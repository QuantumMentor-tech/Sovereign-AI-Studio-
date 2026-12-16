"""
User-provided data summary builder for Step 69 (no live account connection or fabricated metrics).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.marketing_agent.models import CreateDataSummaryRequest


def build_data_summary(req: CreateDataSummaryRequest) -> dict[str, Any]:
    vals = req.values
    metrics = (
        {
            "count": len(vals),
            "sum": round(sum(vals), 4),
            "average": round(sum(vals) / len(vals), 4),
            "min": min(vals),
            "max": max(vals),
        }
        if vals
        else {"count": 0, "note": "No numeric values provided; missing values not fabricated."}
    )
    return {
        "summary_id": f"mdsum-{uuid.uuid4().hex[:12]}",
        "project_id": req.project_id,
        "source_file": req.source_file,
        "data_period": req.data_period,
        "metrics": metrics,
        "missing_values_count": 0 if vals else 1,
        "live_account_connected": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
