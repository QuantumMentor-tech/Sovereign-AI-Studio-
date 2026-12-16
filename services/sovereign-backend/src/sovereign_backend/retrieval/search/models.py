"""
Search models for Step 62.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class RankedCandidate:
    retrieval_chunk_id: str
    score: float
    rank: int
    chunk: dict[str, Any]
    source: dict[str, Any]
    matched_terms: list[str] = field(default_factory=list)
