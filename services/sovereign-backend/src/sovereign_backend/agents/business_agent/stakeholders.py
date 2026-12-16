"""
Stakeholder profile helpers for Step 67.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_stakeholder_profile(
    *,
    project_id: str,
    name: str,
    role: str = "",
    organization: str = "",
    communication_style: str = "professional",
    confidentiality: str = "internal",
) -> dict[str, Any]:
    return {
        "stakeholder_profile_id": f"bstk-{uuid.uuid4().hex[:12]}",
        "project_id": project_id,
        "name": name,
        "role": role,
        "organization": organization,
        "communication_style": communication_style,
        "confidentiality": confidentiality,
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
