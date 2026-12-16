"""
Bounded multi-step planning helper for Step 64.
"""
from __future__ import annotations

from typing import Any


def build_plan_steps(prompt: str, max_steps: int = 12) -> list[dict[str, Any]]:
    steps = [
        {
            "step_number": 1,
            "title": "Clarify scope and constraints",
            "requires_human_checkpoint": False,
            "summary": "Confirm goal, inputs, and safety boundaries for the request.",
        },
        {
            "step_number": 2,
            "title": "Gather approved local context",
            "requires_human_checkpoint": False,
            "summary": "Review only user-approved session memory, project memory, or RAG collections.",
        },
        {
            "step_number": 3,
            "title": "Draft structured approach",
            "requires_human_checkpoint": True,
            "summary": "Present proposed actions or tool proposals for explicit human review.",
        },
        {
            "step_number": 4,
            "title": "Verify and finalize output",
            "requires_human_checkpoint": False,
            "summary": "Validate output against privacy, grounding, and uncertainty requirements.",
        },
    ]
    return steps[: max(1, max_steps)]
