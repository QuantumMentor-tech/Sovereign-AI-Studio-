"""
Retention and deletion policy helpers for Step 61.
Never deletes original user files, Step 28 artifacts, or Step 55 browser sources.
"""
from __future__ import annotations


def clamp_retention_days(days: int) -> int:
    return max(1, min(int(days), 3650))
