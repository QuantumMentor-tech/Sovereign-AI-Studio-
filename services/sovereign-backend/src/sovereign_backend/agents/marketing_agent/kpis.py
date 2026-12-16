"""
KPI definition helper for Step 69 (never fabricates live measurement data).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_kpi_record(project_id: str, kpi_name: str) -> dict[str, Any]:
    return {
        "kpi_id": f"mkpi-{uuid.uuid4().hex[:12]}",
        "project_id": project_id,
        "kpi_name": kpi_name,
        "live_data_available": False,
        "note": "Live measurement data unavailable; provide user-exported reports for measured values.",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
