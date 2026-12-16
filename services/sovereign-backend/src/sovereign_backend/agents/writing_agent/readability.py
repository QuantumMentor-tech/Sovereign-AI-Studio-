"""
Readability indicators for Step 66 (informational, not objective quality).
"""
from __future__ import annotations

import re
from typing import Any


def analyze_readability(content: str) -> dict[str, Any]:
    words = content.split()
    sentences = [s for s in re.split(r"[.!?]+", content) if s.strip()]
    headings = [line for line in content.splitlines() if line.lstrip().startswith("#")]
    avg_sentence_len = round(len(words) / max(1, len(sentences)), 1)
    return {
        "word_count": len(words),
        "character_count": len(content),
        "sentence_count": len(sentences),
        "average_sentence_length": avg_sentence_len,
        "heading_count": len(headings),
    }
