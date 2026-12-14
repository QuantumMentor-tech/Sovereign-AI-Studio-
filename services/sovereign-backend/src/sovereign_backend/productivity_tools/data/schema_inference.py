"""
Bounded schema inference and data profiling for Step 56.
"""
from __future__ import annotations

import json
from typing import Any


def infer_schema_and_profile(records: list[dict[str, Any]]) -> dict[str, Any]:
    sample = records[:1000]
    field_types: dict[str, set[str]] = {}
    null_counts: dict[str, int] = {}

    for rec in sample:
        for k, v in rec.items():
            field_types.setdefault(k, set())
            if v is None or v == "":
                null_counts[k] = null_counts.get(k, 0) + 1
            elif isinstance(v, bool):
                field_types[k].add("boolean")
            elif isinstance(v, int):
                field_types[k].add("integer")
            elif isinstance(v, float):
                field_types[k].add("number")
            elif isinstance(v, (list, dict)):
                field_types[k].add("object")
            else:
                field_types[k].add("string")

    schema: list[dict[str, Any]] = []
    for field_name, types in field_types.items():
        if len(types) == 1:
            inferred = next(iter(types))
            conf = "high" if len(sample) >= 5 else "medium"
        elif len(types) > 1:
            inferred = "mixed"
            conf = "low"
        else:
            inferred = "unknown"
            conf = "unknown"
        schema.append({
            "field": field_name,
            "inferred_type": inferred,
            "confidence": conf,
            "null_count": null_counts.get(field_name, 0),
        })

    seen: set[str] = set()
    dup_count = 0
    for rec in sample:
        key = json.dumps(rec, sort_keys=True, default=str)
        if key in seen:
            dup_count += 1
        else:
            seen.add(key)

    return {
        "record_count": len(records),
        "field_count": len(schema),
        "schema": schema,
        "null_counts": null_counts,
        "duplicate_count": dup_count,
    }
