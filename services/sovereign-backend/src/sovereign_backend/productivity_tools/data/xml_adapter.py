"""
Hardened XML adapter for Step 56 (XXE, DTD, XInclude, and depth-bomb blocked).
"""
from __future__ import annotations

import hashlib
from typing import Any

from sovereign_backend.productivity_tools.limits import MAX_DATA_INPUT_BYTES
from sovereign_backend.productivity_tools.security_policy import assert_safe_xml_bytes


def parse_xml_records(*, data: bytes) -> tuple[list[dict[str, Any]], list[str], str]:
    if len(data) > MAX_DATA_INPUT_BYTES:
        raise ValueError(f"XML input exceeds maximum size ({MAX_DATA_INPUT_BYTES} bytes).")
    root = assert_safe_xml_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    records: list[dict[str, Any]] = []
    for child in list(root)[:1000]:
        rec: dict[str, Any] = {"_tag": child.tag.split("}")[-1]}
        for sub in list(child)[:100]:
            rec[sub.tag.split("}")[-1]] = (sub.text or "").strip()[:500]
        if len(rec) == 1 and child.text:
            rec["text"] = child.text.strip()[:500]
        records.append(rec)
    return records, [], digest
