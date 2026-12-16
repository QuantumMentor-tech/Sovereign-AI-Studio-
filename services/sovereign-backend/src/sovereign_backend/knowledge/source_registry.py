"""
Source registry helpers for Step 61.
"""
from __future__ import annotations

from sovereign_backend.knowledge.models import MAX_SOURCES_PER_COLLECTION


def check_collection_source_capacity(current_count: int) -> None:
    if current_count >= MAX_SOURCES_PER_COLLECTION:
        raise ValueError(f"Collection reached maximum source limit ({MAX_SOURCES_PER_COLLECTION}).")
