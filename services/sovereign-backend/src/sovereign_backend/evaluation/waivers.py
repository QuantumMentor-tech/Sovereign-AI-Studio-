"""
Waiver validation for Step 70 (critical/security failures cannot be waived).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.evaluation.models import WaiveFindingRequest
from sovereign_backend.evaluation.policy import is_waivable_finding


def create_waiver(
    *,
    finding: dict[str, Any],
    req: WaiveFindingRequest,
) -> dict[str, Any]:
    if not is_waivable_finding(finding["severity"], finding["failure_category"]):
        raise PermissionError(
            f"Finding {finding['finding_id']} ({finding['severity']} / {finding['failure_category']}) cannot be waived."
        )
    if not req.approved_by_user:
        raise PermissionError("Waiver requires explicit user approval.")
    return {
        "waiver_id": f"ewaiv-{uuid.uuid4().hex[:12]}",
        "finding_id": finding["finding_id"],
        "reason": req.reason,
        "risk": req.risk,
        "owner": req.owner,
        "expiration": req.expiration,
        "mitigation": req.mitigation,
        "approved_by_user": req.approved_by_user,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
