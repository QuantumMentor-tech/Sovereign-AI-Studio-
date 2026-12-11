"""
Revocation helper (Step 48).
"""
from __future__ import annotations

from datetime import datetime, timezone
import uuid


def make_revocation_tuple(*, target_kind: str, target_id: str, reason_code: str) -> tuple[str, str, str, str, str]:
    return (
        f"rev-{uuid.uuid4().hex}",
        target_kind,
        target_id,
        reason_code,
        datetime.now(timezone.utc).isoformat(),
    )
