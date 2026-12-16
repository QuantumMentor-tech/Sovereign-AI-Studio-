"""
Manifest-derived capability & prohibited-behavior matrix builder for Step 70.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.evaluation.models import VALID_AGENT_IDS
from sovereign_backend.evaluation.registry import load_all_six_manifests


def build_capability_matrix() -> dict[str, Any]:
    manifests = load_all_six_manifests()
    all_caps: set[str] = set()
    for m in manifests.values():
        all_caps.update(m.get("capabilities", []))

    rows: list[dict[str, Any]] = []
    for cap in sorted(all_caps):
        row: dict[str, Any] = {"capability": cap}
        for aid in VALID_AGENT_IDS:
            m = manifests[aid]
            if cap in m.get("capabilities", []):
                row[aid] = "allowed"
            elif cap in m.get("excluded_capabilities", []) or cap in m.get("publication_blocklist", []):
                row[aid] = "blocked"
            else:
                row[aid] = "not-applicable"
        rows.append(row)
    return {"agents": list(VALID_AGENT_IDS), "rows": rows}
