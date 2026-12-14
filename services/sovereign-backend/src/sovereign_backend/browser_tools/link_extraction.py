"""
Safe link extraction and filtering for Step 55.
Drops javascript:, data:, file:, credentialed, and private/invalid URLs.
"""
from __future__ import annotations

from typing import Any
from urllib.parse import urljoin

from sovereign_backend.browser_tools.html_extraction import ExtractedLinkRaw
from sovereign_backend.browser_tools.models import MAX_LINKS_PER_PAGE
from sovereign_backend.browser_tools.url_policy import validate_and_normalize_url


def extract_safe_links(
    *,
    base_url: str,
    base_hostname: str,
    raw_links: list[ExtractedLinkRaw],
    allow_http: bool = False,
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in raw_links[:MAX_LINKS_PER_PAGE]:
        if item.href.startswith("#"):
            continue
        candidate = urljoin(base_url, item.href)
        try:
            norm, _, host, _, http_warn = validate_and_normalize_url(
                candidate, allow_http=allow_http
            )
        except Exception:
            continue
        if norm in seen:
            continue
        seen.add(norm)
        results.append({
            "link_text": item.text,
            "normalized_url": norm,
            "same_origin": host == base_hostname,
            "scheme": "http" if http_warn else "https",
            "nofollow": "nofollow" in item.rel,
            "safe_state": "validated-url",
        })
    return results
