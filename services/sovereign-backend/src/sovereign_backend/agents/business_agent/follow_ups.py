"""
Follow-up draft helper for Step 67 (no fabricated urgency or prior sends).
"""
from __future__ import annotations


def build_follow_up_note(prior_summary: str, next_action: str) -> str:
    return f"Following up on: {prior_summary}. Requested next step: {next_action}."
