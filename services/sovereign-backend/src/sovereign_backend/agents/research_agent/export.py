"""
Local-only report export proposal builder for Step 68.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.research_agent.models import ExportReportRequest


def build_research_export(
    *,
    research_report_id: str,
    research_project_id: str,
    req: ExportReportRequest,
) -> dict[str, Any]:
    if ".." in req.filename or "/" in req.filename or "\\" in req.filename:
        raise ValueError("Export filename must be a safe basename without path separators.")
    return {
        "export_id": f"rexp-{uuid.uuid4().hex[:12]}",
        "research_report_id": research_report_id,
        "research_project_id": research_project_id,
        "export_format": req.export_format,
        "filename": req.filename,
        "package": {
            "local_only": True,
            "published": False,
        },
        "status": "proposed",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
