"""
Source diversity check for Step 68.
"""
from __future__ import annotations

from typing import Any


def check_source_diversity(sources: list[dict[str, Any]]) -> list[str]:
    if len(sources) <= 1:
        return []
    publishers = {s.get("publisher", "") for s in sources}
    if len(publishers) == 1:
        return ["All selected sources share a single publisher; consider adding independent sources."]
    return []
