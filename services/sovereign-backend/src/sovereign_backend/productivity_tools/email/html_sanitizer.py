"""
Email HTML sanitizer for Step 56.
Strips scripts, styles, forms, remote images, and tracking pixels; converts to safe text.
"""
from __future__ import annotations

import re

from sovereign_backend.browser_tools.html_extraction import parse_html_document
from sovereign_backend.browser_tools.readable_text import extract_readable_text


def sanitize_email_html(raw_html: str) -> tuple[str, list[str]]:
    warnings: list[str] = []
    lower = raw_html.lower()
    if "<script" in lower:
        warnings.append("email_html_scripts_removed")
    if "<form" in lower:
        warnings.append("email_html_forms_removed")
    if "<img" in lower:
        if re.search(r"<img[^>]+(?:width=['\"]?1|height=['\"]?1)", lower):
            warnings.append("tracking_pixel_blocked")
        warnings.append("remote_images_blocked")

    parsed = parse_html_document(raw_html)
    readable, _ = extract_readable_text(parsed)
    return readable, warnings
