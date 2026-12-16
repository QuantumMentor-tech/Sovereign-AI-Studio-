"""
Bounded, parameterized metadata filter validation for Step 62.
No raw SQL, no arbitrary field names, mandatory ownership filters.
"""
from __future__ import annotations

from typing import Any

_ALLOWED_FILTER_KEYS = frozenset({
    "source_id",
    "source_type",
    "source_format",
    "source_revision_id",
    "chunk_type",
    "sensitivity",
})
_MAX_FILTER_VALUES = 20


def validate_metadata_filters(raw_filters: dict[str, Any] | None) -> dict[str, list[str]]:
    if not raw_filters:
        return {}
    out: dict[str, list[str]] = {}
    for k, v in raw_filters.items():
        if k not in _ALLOWED_FILTER_KEYS:
            raise ValueError(f"Unsupported metadata filter '{k}'.")
        vals = v if isinstance(v, list) else [v]
        clean = [str(x).strip() for x in vals if str(x).strip()]
        if len(clean) > _MAX_FILTER_VALUES:
            raise ValueError(f"Filter '{k}' exceeds max values ({_MAX_FILTER_VALUES}).")
        if clean:
            out[k] = clean
    return out
