"""
Chunk provenance helpers for Step 62 (never exposes private paths).
"""
from __future__ import annotations

from typing import Any


def build_chunk_provenance(chunk: dict[str, Any], source: dict[str, Any]) -> dict[str, Any]:
    return {
        "knowledge_collection_id": chunk["knowledge_collection_id"],
        "source_id": chunk["source_id"],
        "source_revision_id": chunk["source_revision_id"],
        "source_title": source.get("safe_name", ""),
        "source_format": source.get("detected_format", ""),
        "heading_path": chunk.get("heading_path", ""),
        "source_locator": chunk.get("source_locator") or {},
    }
