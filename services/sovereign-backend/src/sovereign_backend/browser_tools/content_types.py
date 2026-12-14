"""
Content-Type and Content-Disposition policy for Step 55.
Blocks binary downloads, executables, archives, and attachment dispositions.
"""
from __future__ import annotations

ALLOWED_TEXT_CONTENT_TYPES: frozenset[str] = frozenset({
    "text/html",
    "text/plain",
    "application/xhtml+xml",
    "application/json",
    "application/xml",
    "text/xml",
})

METADATA_ONLY_CONTENT_TYPES: frozenset[str] = frozenset({
    "application/pdf",
})


class ContentTypePolicyError(PermissionError):
    """Raised when a response content type or disposition is blocked."""

    def __init__(self, message: str, *, code: str = "unsupported_content_type") -> None:
        super().__init__(message)
        self.code = code


def validate_response_content_policy(
    *,
    content_type_header: str | None,
    content_disposition_header: str | None,
) -> tuple[str, bool]:
    """
    Returns (normalized_mime_type, metadata_only).
    Raises ContentTypePolicyError if blocked or download-blocked.
    """
    if content_disposition_header and "attachment" in content_disposition_header.lower():
        raise ContentTypePolicyError(
            "File attachment downloads are blocked in Step 55.",
            code="download-blocked",
        )

    raw_ct = (content_type_header or "text/plain").split(";", 1)[0].strip().lower()
    if raw_ct in ALLOWED_TEXT_CONTENT_TYPES:
        return raw_ct, False
    if raw_ct in METADATA_ONLY_CONTENT_TYPES:
        return raw_ct, True

    raise ContentTypePolicyError(
        f"Content-Type '{raw_ct}' is blocked by Step 55 policy.",
        code="unsupported_content_type",
    )
