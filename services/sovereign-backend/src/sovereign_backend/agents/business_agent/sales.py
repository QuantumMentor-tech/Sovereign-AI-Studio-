"""
Sales-outreach draft helper for Step 67 (no scraping, tracking, or bulk send).
"""
from __future__ import annotations


def check_sales_boundaries(body: str) -> list[str]:
    warnings: list[str] = []
    if "tracking" in body.lower():
        warnings.append("Sales outreach must not include hidden tracking.")
    return warnings
