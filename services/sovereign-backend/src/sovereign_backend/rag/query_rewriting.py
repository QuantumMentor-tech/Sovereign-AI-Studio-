"""
Optional local-only query rewriting for Step 63 (disabled by default; fails safe to original query).
"""
from __future__ import annotations

from typing import Any


def rewrite_query_locally(
    original_query: str,
    *,
    enabled: bool = False,
) -> dict[str, Any]:
    clean = (original_query or "").strip()
    if not enabled:
        return {
            "original_query": clean,
            "rewritten_queries": [],
            "safe_keywords": [],
            "entities": [],
            "date_constraints": [],
            "language": "en",
            "confidence": "disabled",
        }
    keywords = [w.strip(".,?!:;\"'()[]{}") for w in clean.split() if len(w.strip(".,?!:;")) > 3][:8]
    return {
        "original_query": clean,
        "rewritten_queries": [clean][:3],
        "safe_keywords": keywords,
        "entities": [],
        "date_constraints": [],
        "language": "en",
        "confidence": "deterministic-local",
    }
