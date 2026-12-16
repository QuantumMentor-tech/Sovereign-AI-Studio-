"""
Local-only export proposal builder for Step 69 (never publishes, sends, or spends).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.marketing_agent.models import ExportMarketingRequest


def build_marketing_export(
    *,
    artifact_id: str,
    req: ExportMarketingRequest,
) -> dict[str, Any]:
    if ".." in req.filename or "/" in req.filename or "\\" in req.filename:
        raise ValueError("Export filename must be a safe basename without path separators.")
    return {
        "export_id": f"mktexp-{uuid.uuid4().hex[:12]}",
        "artifact_id": artifact_id,
        "export_format": req.export_format,
        "filename": req.filename,
        "package": {
            "local_only": True,
            "published": False,
            "ad_spend": 0,
            "notice": "Sovereign AI Studio prepares campaign plans and drafts only. It does not launch campaigns, purchase ads, publish posts, or send messages.",
        },
        "status": "proposed",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
