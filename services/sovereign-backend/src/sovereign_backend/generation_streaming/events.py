"""
Generation event envelope and delta sanitization — Step 36.
Never logs delta text. Rejects disallowed control characters and oversized deltas.
"""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any
from pydantic import BaseModel, ConfigDict

from sovereign_backend.generation_streaming.models import COALESCING_LIMITS, GenerationEventType

__all__ = [
    "GenerationEventEnvelope",
    "sanitize_delta_text",
    "make_generation_event",
]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sanitize_delta_text(text: str) -> str:
    """Strip unsafe control characters (keep newline, CR, tab) and enforce 4 KiB UTF-8 cap."""
    if not text:
        return ""
    cleaned_chars: list[str] = []
    for ch in text:
        code = ord(ch)
        if code == 0x7F or (code < 0x20 and ch not in ("\n", "\r", "\t")):
            continue
        cleaned_chars.append(ch)
    cleaned = "".join(cleaned_chars)
    encoded = cleaned.encode("utf-8")
    max_bytes = COALESCING_LIMITS["max_delta_bytes"]
    if len(encoded) > max_bytes:
        cleaned = encoded[:max_bytes].decode("utf-8", errors="ignore")
    return cleaned


class GenerationEventEnvelope(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    event_id: int
    event_type: GenerationEventType
    backend_session_id: str
    generation_run_id: str
    session_id: str
    generation_sequence: int
    occurred_at: str
    payload: dict[str, Any]


def make_generation_event(
    *,
    event_id: int,
    event_type: GenerationEventType,
    backend_session_id: str,
    generation_run_id: str,
    session_id: str,
    generation_sequence: int,
    payload: dict[str, Any],
) -> GenerationEventEnvelope:
    return GenerationEventEnvelope(
        event_id=event_id,
        event_type=event_type,
        backend_session_id=backend_session_id,
        generation_run_id=generation_run_id,
        session_id=session_id,
        generation_sequence=generation_sequence,
        occurred_at=_now(),
        payload=payload,
    )
