"""
Fixed request-header allowlist and transparent User-Agent for Step 55.
"""
from __future__ import annotations

ALLOWED_REQUEST_HEADERS: frozenset[str] = frozenset({
    "Accept",
    "Accept-Language",
    "User-Agent",
    "Cache-Control",
    "If-None-Match",
    "If-Modified-Since",
})

SOVEREIGN_USER_AGENT = "SovereignAIStudio-Research/1.0 (+local-research)"


def build_safe_request_headers(
    *,
    if_none_match: str | None = None,
    if_modified_since: str | None = None,
) -> dict[str, str]:
    headers: dict[str, str] = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,text/plain;q=0.8,application/json;q=0.7",
        "Accept-Language": "en-US,en;q=0.9",
        "User-Agent": SOVEREIGN_USER_AGENT,
        "Cache-Control": "no-cache",
    }
    if if_none_match:
        headers["If-None-Match"] = if_none_match[:200]
    if if_modified_since:
        headers["If-Modified-Since"] = if_modified_since[:100]
    return headers
