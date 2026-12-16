"""
Competitor analysis helper for Step 69 (public evidence only, no fabricated traffic).
"""
from __future__ import annotations

from typing import Any


def build_competitor_summary(competitor_name: str, public_notes: list[str]) -> dict[str, Any]:
    return {
        "competitor": competitor_name,
        "public_notes": public_notes,
        "traffic_estimates_fabricated": False,
    }
