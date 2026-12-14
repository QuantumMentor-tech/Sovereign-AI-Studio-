"""
Plain-text and Markdown document adapters for Step 56.
"""
from __future__ import annotations

import hashlib
import re
from typing import Any

from sovereign_backend.productivity_tools.limits import MAX_DOCUMENT_INPUT_BYTES, MAX_EXTRACTED_DOCUMENT_TEXT_BYTES


def parse_text_or_markdown(*, data: bytes, fmt: str, safe_filename: str) -> dict[str, Any]:
    if len(data) > MAX_DOCUMENT_INPUT_BYTES:
        raise ValueError(f"Document exceeds maximum input size ({MAX_DOCUMENT_INPUT_BYTES} bytes).")
    text = data.decode("utf-8", errors="strict")
    warnings: list[str] = []
    if "<script" in text.lower():
        warnings.append("active_script_tag_stripped")
        text = re.sub(r"<script\b[^>]*>.*?</script>", "", text, flags=re.IGNORECASE | re.DOTALL)

    lines = text.splitlines()
    title = safe_filename
    sections: list[dict[str, Any]] = []
    paragraphs: list[str] = []
    for line in lines:
        s = line.strip()
        if fmt == "md" and s.startswith("#"):
            hashes = len(s) - len(s.lstrip("#"))
            heading = s[hashes:].strip()[:200]
            if hashes == 1 and title == safe_filename and heading:
                title = heading
            sections.append({"heading_level": min(hashes, 6), "heading_text": heading})
        elif s:
            paragraphs.append(s)

    preview_text = text.encode("utf-8")[:MAX_EXTRACTED_DOCUMENT_TEXT_BYTES].decode("utf-8", errors="ignore")
    return {
        "format": fmt,
        "title": title,
        "author": "unknown",
        "page_count": 1,
        "section_count": len(sections),
        "paragraph_count": len(paragraphs),
        "table_count": 0,
        "link_count": 0,
        "extraction_confidence": "high",
        "content_digest": hashlib.sha256(data).hexdigest(),
        "warnings": warnings,
        "preview": {
            "headings": [s["heading_text"] for s in sections[:50]],
            "paragraphs": paragraphs[:50],
            "text_excerpt": preview_text[:4000],
        },
    }
