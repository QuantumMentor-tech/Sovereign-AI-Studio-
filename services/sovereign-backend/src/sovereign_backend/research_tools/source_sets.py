"""
Source-set validation helpers for Step 55.
"""
from __future__ import annotations

from sovereign_backend.research_tools.models import MAX_SOURCES_PER_SET, SourceSetRecord


def assert_source_set_writable(source_set: SourceSetRecord) -> None:
    if source_set.status != "active":
        raise ValueError(f"Source set '{source_set.source_set_id}' is archived and cannot be modified.")
    if source_set.source_count >= MAX_SOURCES_PER_SET:
        raise ValueError(f"Source set '{source_set.source_set_id}' reached maximum capacity ({MAX_SOURCES_PER_SET}).")
