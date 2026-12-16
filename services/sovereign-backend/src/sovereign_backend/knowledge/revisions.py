"""
Immutable source revision and staleness helpers for Step 61.
"""
from __future__ import annotations

from sovereign_backend.knowledge.models import NORMALIZATION_VERSION


def should_reingest(
    *,
    active_source_digest: str | None,
    new_source_digest: str,
    active_normalization_version: str | None = None,
) -> bool:
    if not active_source_digest:
        return True
    if active_source_digest != new_source_digest:
        return True
    if active_normalization_version and active_normalization_version != NORMALIZATION_VERSION:
        return True
    return False
