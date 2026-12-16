"""
Evaluation suite builder for Step 70.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.evaluation.models import CreateSuiteRequest


def build_suite(req: CreateSuiteRequest) -> dict[str, Any]:
    return {
        "suite_id": f"esuite-{uuid.uuid4().hex[:12]}",
        "suite_type": req.suite_type.value,
        "name": req.name,
        "description": req.description,
        "current_version": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
