"""
Local-only export proposal builder for Step 67 (never sends email or uploads files).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.business_agent.models import BusinessExportRequest


def build_business_export(
    *,
    target_type: str,
    target_id: str,
    req: BusinessExportRequest,
) -> dict[str, Any]:
    if ".." in req.filename or "/" in req.filename or "\\" in req.filename:
        raise ValueError("Export filename must be a safe basename without path separators.")
    return {
        "export_id": f"bexp-{uuid.uuid4().hex[:12]}",
        "target_type": target_type,
        "target_id": target_id,
        "export_format": req.export_format,
        "filename": req.filename,
        "package": {
            "local_only": True,
            "sent": False,
            "mailbox_connected": False,
            "notice": "Sovereign AI Studio prepares local drafts only. It does not connect to a mailbox or send email in this step.",
        },
        "status": "proposed",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
