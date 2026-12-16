"""
Provenance metadata builders for Step 61.
"""
from __future__ import annotations

from typing import Any


def build_source_provenance(
    *,
    source: dict[str, Any],
    revision: dict[str, Any],
    locator: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "knowledge_collection_id": source["knowledge_collection_id"],
        "source_id": source["source_id"],
        "source_revision_id": revision["source_revision_id"],
        "revision_number": revision["revision_number"],
        "safe_name": source["safe_name"],
        "source_type": source["source_type"],
        "format": revision["format"],
        "source_digest_prefix": revision["source_digest"][:12],
        "locator": locator or {},
    }
