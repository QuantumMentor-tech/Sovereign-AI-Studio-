"""
Bounded JSON and JSONL adapters with nesting-depth enforcement for Step 56.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from sovereign_backend.productivity_tools.limits import MAX_DATA_INPUT_BYTES, MAX_JSON_NESTING_DEPTH


def _measure_depth(obj: Any, current: int = 1) -> int:
    if current > MAX_JSON_NESTING_DEPTH:
        raise ValueError(f"JSON nesting depth exceeds maximum limit ({MAX_JSON_NESTING_DEPTH}).")
    if isinstance(obj, dict):
        return max((_measure_depth(v, current + 1) for v in obj.values()), default=current)
    if isinstance(obj, list):
        return max((_measure_depth(v, current + 1) for v in obj), default=current)
    return current


def parse_json_or_jsonl(*, data: bytes, fmt: str) -> tuple[list[dict[str, Any]], list[str], str]:
    if len(data) > MAX_DATA_INPUT_BYTES:
        raise ValueError(f"Data input exceeds maximum size ({MAX_DATA_INPUT_BYTES} bytes).")
    text = data.decode("utf-8", errors="strict")
    digest = hashlib.sha256(data).hexdigest()
    warnings: list[str] = []
    records: list[dict[str, Any]] = []

    if fmt == "json":
        parsed = json.loads(text)
        _measure_depth(parsed)
        if isinstance(parsed, list):
            for item in parsed[:10_000]:
                records.append(item if isinstance(item, dict) else {"value": item})
        elif isinstance(parsed, dict):
            records.append(parsed)
        else:
            records.append({"value": parsed})
    else:
        for idx, line in enumerate(text.splitlines()):
            s = line.strip()
            if not s:
                continue
            try:
                obj = json.loads(s)
                _measure_depth(obj)
                records.append(obj if isinstance(obj, dict) else {"value": obj})
            except json.JSONDecodeError:
                warnings.append(f"malformed_jsonl_line_{idx + 1}")

    return records, warnings, digest
