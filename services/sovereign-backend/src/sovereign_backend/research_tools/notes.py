"""
Research-note validation helpers for Step 55.
"""
from __future__ import annotations


def validate_research_note(*, title: str, body_markdown: str, source_ids: list[str]) -> tuple[str, str]:
    clean_title = title.strip()[:300]
    clean_body = body_markdown.strip()[:50_000]
    if not clean_title:
        raise ValueError("Research note title is required.")
    if not clean_body:
        raise ValueError("Research note body is required.")
    if not source_ids:
        raise ValueError("Research note must reference at least one source_id.")
    return clean_title, clean_body
