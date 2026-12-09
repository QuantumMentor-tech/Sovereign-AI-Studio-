"""
Plain-text prompt renderer for local sessions — Step 35.
Renders system instruction, optional instruction fragment, and chronologically ordered messages.
No executable template language.
"""
from __future__ import annotations
from typing import Optional

from sovereign_backend.sessions.models import SessionMessageResponse

__all__ = ["render_session_prompt"]


def render_session_prompt(
    *,
    system_instruction: Optional[str],
    instruction_fragment: Optional[str],
    messages: list[SessionMessageResponse],
    included_message_ids: list[str],
) -> str:
    """Render deterministic plain-text prompt from included messages."""
    included_set = set(included_message_ids)
    ordered = sorted(
        (m for m in messages if m.message_id in included_set and m.status == "committed"),
        key=lambda m: (m.sequence_number, m.message_id),
    )

    sections: list[str] = []
    if system_instruction and system_instruction.strip():
        sections.append(f"[System]\n{system_instruction.strip()}")

    if instruction_fragment and instruction_fragment.strip():
        sections.append(f"[Instruction]\n{instruction_fragment.strip()}")

    for msg in ordered:
        role_label = msg.role.capitalize()
        sections.append(f"[{role_label}]\n{msg.content}")

    sections.append("[Assistant]")
    return "\n\n".join(sections)
