"""
Source-use policy validation for Step 66: Sovereign Writing and Publishing Agent.
Blocks removed/inactive sources and enforces local-only handling for confidential sources.
"""
from __future__ import annotations

from sovereign_backend.agents.writing_agent.models import SourceBindingInput


def validate_sources(
    sources: list[SourceBindingInput],
    *,
    external_selected: bool = False,
) -> None:
    for s in sources:
        if not s.active:
            raise ValueError(f"Removed or inactive source cannot be cited: {s.source_id}")
        if s.confidential and external_selected:
            raise PermissionError(
                f"Confidential source '{s.source_id}' requires local processing."
            )
