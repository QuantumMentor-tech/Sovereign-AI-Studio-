"""
Artifact-revision awareness helpers for Step 60 (never duplicates artifact content).
"""
from __future__ import annotations

from typing import Any


def evaluate_artifact_reference(
    item: dict[str, Any],
    *,
    artifact_revisions: dict[str, int | str] | None = None,
    unavailable_artifact_ids: set[str] | None = None,
) -> tuple[str, str] | None:
    sv = item.get("structured_value") or {}
    art_id = sv.get("artifact_id")
    if not art_id:
        return None
    if unavailable_artifact_ids is not None and art_id in unavailable_artifact_ids:
        return "invalid-reference", f"Referenced artifact '{art_id}' is archived or unavailable."
    ref_rev = sv.get("artifact_revision")
    if artifact_revisions is not None and art_id in artifact_revisions:
        cur_rev = artifact_revisions[art_id]
        if ref_rev is not None and str(ref_rev) != str(cur_rev):
            return "stale", f"Artifact '{art_id}' revision changed from {ref_rev} to {cur_rev}."
    return None
