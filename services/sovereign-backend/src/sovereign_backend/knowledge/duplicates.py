"""
Deterministic duplicate detection for Step 61 (no semantic/embedding deduplication).
"""
from __future__ import annotations

from typing import Any


def detect_duplicate_state(
    *,
    source_digest: str,
    safe_name: str,
    size_bytes: int,
    existing_sources: list[dict[str, Any]],
    source_id: str | None = None,
) -> tuple[str, str | None]:
    for src in existing_sources:
        if src.get("status") in {"removed", "deleted"}:
            continue
        if source_id and src.get("source_id") == source_id:
            if src.get("source_digest") == source_digest:
                return "exact-duplicate", src["source_id"]
            return "same-source-new-revision", src["source_id"]
        if src.get("source_digest") == source_digest:
            return "exact-duplicate", src["source_id"]

    clean_name = safe_name.strip().lower()
    for src in existing_sources:
        if src.get("status") in {"removed", "deleted"}:
            continue
        if src.get("safe_name", "").strip().lower() == clean_name and abs(int(src.get("size_bytes", 0)) - size_bytes) <= 256:
            return "possible-duplicate", src["source_id"]

    return "unique", None
