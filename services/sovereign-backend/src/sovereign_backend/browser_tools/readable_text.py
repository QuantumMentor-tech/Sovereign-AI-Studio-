"""
Readable-text extractor with bounded output and confidence classification.
"""
from __future__ import annotations

from sovereign_backend.browser_tools.html_extraction import HtmlParseResult
from sovereign_backend.browser_tools.models import MAX_EXTRACTED_TEXT_BYTES


def extract_readable_text(parsed: HtmlParseResult) -> tuple[str, str]:
    """
    Returns (readable_text, extraction_confidence).
    """
    lines: list[str] = []
    for tag, text in parsed.blocks:
        if tag.startswith("h"):
            level = int(tag[1]) if len(tag) > 1 and tag[1].isdigit() else 2
            lines.append(f"{'#' * min(level, 6)} {text}")
        elif tag == "li":
            lines.append(f"- {text}")
        else:
            lines.append(text)

    combined = "\n\n".join(lines).strip()
    encoded = combined.encode("utf-8")
    if len(encoded) > MAX_EXTRACTED_TEXT_BYTES:
        combined = encoded[:MAX_EXTRACTED_TEXT_BYTES].decode("utf-8", errors="ignore")

    if len(combined) >= 200 and parsed.title:
        confidence = "high"
    elif len(combined) >= 40:
        confidence = "medium"
    elif len(combined) > 0:
        confidence = "low"
    else:
        confidence = "unknown"

    return combined, confidence
