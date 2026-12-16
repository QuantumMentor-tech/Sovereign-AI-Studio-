"""
Normalized search result formatting and snippet sanitization for Step 62.
"""
from __future__ import annotations

import html
import re
from typing import Any

_TAG_RE = re.compile(r"<[^>]+>")


def build_safe_snippet(text: str, max_chars: int = 320) -> str:
    no_html = _TAG_RE.sub(" ", text or "")
    collapsed = " ".join(no_html.split())
    escaped = html.escape(collapsed, quote=False)
    if len(escaped) <= max_chars:
        return escaped
    return escaped[: max_chars - 3].rstrip() + "..."


def format_search_result(
    *,
    chunk: dict[str, Any],
    source: dict[str, Any],
    final_rank: int,
    staleness_state: str,
    explanation: dict[str, Any],
    keyword_score: float | None = None,
    vector_score: float | None = None,
    hybrid_score: float | None = None,
    keyword_rank: int | None = None,
    vector_rank: int | None = None,
    include_snippet: bool = True,
) -> dict[str, Any]:
    return {
        "search_result_id": f"sres_{chunk['retrieval_chunk_id'][:12]}_{final_rank}",
        "retrieval_chunk_id": chunk["retrieval_chunk_id"],
        "collection_id": chunk["knowledge_collection_id"],
        "source_id": chunk["source_id"],
        "source_revision_id": chunk["source_revision_id"],
        "source_title": source.get("safe_name", ""),
        "source_format": source.get("detected_format", ""),
        "chunk_type": chunk["chunk_type"],
        "heading_path": chunk.get("heading_path", ""),
        "source_locator": chunk.get("source_locator") or {},
        "safe_snippet": build_safe_snippet(chunk["normalized_text"]) if include_snippet else "",
        "keyword_score": keyword_score,
        "vector_score": vector_score,
        "hybrid_score": hybrid_score,
        "keyword_rank": keyword_rank,
        "vector_rank": vector_rank,
        "final_rank": final_rank,
        "staleness_state": staleness_state,
        "explanation": explanation,
    }
