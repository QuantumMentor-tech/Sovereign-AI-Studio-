"""
Deterministic session-memory candidate extraction for Step 58.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.memory.sensitivity import scan_memory_text

_PREFIX_MAP: tuple[tuple[str, str, str], ...] = (
    ("decision:", "decision", "user-stated"),
    ("decided:", "decision", "user-stated"),
    ("constraint:", "constraint", "user-stated"),
    ("must:", "constraint", "user-stated"),
    ("goal:", "goal", "user-stated"),
    ("action:", "action-item", "user-stated"),
    ("todo:", "action-item", "user-stated"),
    ("question:", "unresolved-question", "user-stated"),
)


def extract_deterministic_candidates(
    *,
    messages: list[dict[str, Any]],
    max_candidates: int = 20,
) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    for msg in messages:
        role = str(msg.get("role", "user"))
        msg_id = str(msg.get("message_id", ""))
        content = str(msg.get("content", ""))
        if not content.strip():
            continue

        # Skip assistant reasoning or blocked content
        _, blocks = scan_memory_text(content)
        if blocks:
            continue

        for line in content.splitlines():
            stripped = line.strip()
            low = stripped.lower()
            for prefix, mem_type, ver_default in _PREFIX_MAP:
                if low.startswith(prefix):
                    body = stripped[len(prefix):].strip()[:500]
                    if not body:
                        continue
                    ver = ver_default if role == "user" else "assistant-inferred"
                    conf = "high" if role == "user" else "medium"
                    candidates.append({
                        "memory_type": mem_type,
                        "title": f"{mem_type}: {body[:60]}",
                        "safe_summary": body,
                        "structured_value": {"text": body},
                        "source_message_ids": [msg_id] if msg_id else [],
                        "confidence": conf,
                        "verification_state": ver,
                        "sensitivity_category": "internal",
                    })
                    if len(candidates) >= max_candidates:
                        return candidates
    return candidates
