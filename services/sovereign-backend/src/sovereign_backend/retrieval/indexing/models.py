"""
Indexing models for Step 62.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class IndexBuildSummary:
    generation_id: str
    collection_id: str
    chunks_created: int = 0
    vectors_created: int = 0
    keyword_ready: bool = False
    vector_ready: bool = False
    hybrid_ready: bool = False
    warnings: list[str] = field(default_factory=list)
