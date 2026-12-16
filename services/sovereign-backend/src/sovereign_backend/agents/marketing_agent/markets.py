"""
Market profile helper for Step 69.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_market_profile(project_id: str, industry: str) -> dict[str, Any]:
    return {
        "market_profile_id": f"mmkt-{uuid.uuid4().hex[:12]}",
        "project_id": project_id,
        "industry": industry,
        "region": "global",
        "customer_type": "b2b",
        "market_stage": "growing",
        "known_competitors": [],
        "market_assumptions": ["Assumptions labeled pending primary data."],
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
