"""
Deterministic content normalization for Step 61.
"""
from __future__ import annotations

import re

from sovereign_backend.knowledge.models import MAX_NORMALIZED_CHARS_PER_SOURCE

_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def normalize_text(text: str) -> str:
    cleaned = _CONTROL_CHARS_RE.sub("", text or "")
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.rstrip() for ln in cleaned.split("\n")]
    out = "\n".join(lines).strip()
    if len(out) > MAX_NORMALIZED_CHARS_PER_SOURCE:
        out = out[:MAX_NORMALIZED_CHARS_PER_SOURCE]
    return out
