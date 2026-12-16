"""
Deterministic local token estimation for Step 62 (never calls external tokenizers).
"""
from __future__ import annotations


def estimate_chunk_tokens(text: str, *, tokenizer_id: str | None = None) -> tuple[int, str]:
    clean = (text or "").strip()
    if not clean:
        return 0, "estimated"
    # Deterministic ~4 chars/token heuristic when no native tokenizer is loaded
    est = max(1, (len(clean) + 3) // 4)
    conf = "compatible-tokenizer" if tokenizer_id else "estimated"
    return est, conf
