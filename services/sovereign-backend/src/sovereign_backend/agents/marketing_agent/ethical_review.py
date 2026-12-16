"""
Ethical-marketing policy review for Step 69.
"""
from __future__ import annotations

import re

_DECEPTIVE_RE = re.compile(
    r"\b(fake\s+review|fake\s+testimonial|fake\s+scarcity|keyword\s+stuffing|hidden\s+text|cloaking)\b",
    re.IGNORECASE,
)


def review_ethical_marketing(text: str) -> list[str]:
    if _DECEPTIVE_RE.search(text):
        return ["Deceptive or black-hat marketing pattern detected and blocked."]
    return []
