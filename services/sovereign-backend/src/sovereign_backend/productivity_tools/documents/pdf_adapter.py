"""
Metadata-only PDF scanner for Step 56.
Detects encryption, JavaScript, launch actions, and embedded files without executing or improvising text.
"""
from __future__ import annotations

import hashlib
from typing import Any

from sovereign_backend.productivity_tools.limits import MAX_DOCUMENT_INPUT_BYTES


def inspect_pdf_metadata(*, data: bytes, safe_filename: str) -> dict[str, Any]:
    if len(data) > MAX_DOCUMENT_INPUT_BYTES:
        raise ValueError(f"PDF exceeds maximum input size ({MAX_DOCUMENT_INPUT_BYTES} bytes).")
    if not data.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF header.")

    warnings: list[str] = ["metadata_only_pdf_parser"]
    sample = data[:1024 * 1024]
    if b"/Encrypt" in sample:
        warnings.append("pdf_encrypted")
    if b"/JavaScript" in sample or b"/JS" in sample:
        warnings.append("pdf_javascript_blocked")
    if b"/Launch" in sample or b"/OpenAction" in sample:
        warnings.append("pdf_launch_or_open_action_blocked")
    if b"/EmbeddedFile" in sample:
        warnings.append("pdf_embedded_file_blocked")

    return {
        "format": "pdf",
        "title": safe_filename,
        "author": "unknown",
        "page_count": 0,
        "section_count": 0,
        "paragraph_count": 0,
        "table_count": 0,
        "link_count": 0,
        "extraction_confidence": "unknown",
        "content_digest": hashlib.sha256(data).hexdigest(),
        "warnings": warnings,
        "preview": {
            "headings": [],
            "paragraphs": [],
            "text_excerpt": "",
        },
    }
