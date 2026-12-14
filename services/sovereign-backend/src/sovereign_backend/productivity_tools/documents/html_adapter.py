"""
Non-executing HTML document adapter for Step 56.
"""
from __future__ import annotations

import hashlib
from typing import Any

from sovereign_backend.browser_tools.html_extraction import parse_html_document
from sovereign_backend.browser_tools.readable_text import extract_readable_text
from sovereign_backend.productivity_tools.limits import MAX_DOCUMENT_INPUT_BYTES


def parse_html_file(*, data: bytes, safe_filename: str) -> dict[str, Any]:
    if len(data) > MAX_DOCUMENT_INPUT_BYTES:
        raise ValueError(f"HTML document exceeds maximum input size ({MAX_DOCUMENT_INPUT_BYTES} bytes).")
    text = data.decode("utf-8", errors="replace")
    warnings: list[str] = []
    if "<script" in text.lower():
        warnings.append("html_scripts_stripped")
    if "<form" in text.lower():
        warnings.append("html_forms_ignored")

    parsed = parse_html_document(text)
    readable, confidence = extract_readable_text(parsed)
    headings = [b[1] for b in parsed.blocks if b[0].startswith("h")][:50]
    paragraphs = [b[1] for b in parsed.blocks if b[0] == "p"][:50]
    return {
        "format": "html",
        "title": parsed.title or safe_filename,
        "author": parsed.author,
        "page_count": 1,
        "section_count": len(headings),
        "paragraph_count": len(paragraphs),
        "table_count": 0,
        "link_count": len(parsed.links),
        "extraction_confidence": confidence,
        "content_digest": hashlib.sha256(data).hexdigest(),
        "warnings": warnings,
        "preview": {
            "headings": headings,
            "paragraphs": paragraphs,
            "text_excerpt": readable[:4000],
        },
    }
