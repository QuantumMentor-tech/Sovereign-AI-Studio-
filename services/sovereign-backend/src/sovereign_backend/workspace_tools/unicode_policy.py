"""
Unicode normalization and Windows reserved-name checks for Step 52.
"""
from __future__ import annotations

import unicodedata

_CONFUSABLE_SEPARATORS: frozenset[str] = frozenset({
    "\u2215",  # DIVISION SLASH
    "\u2044",  # FRACTION SLASH
    "\uFF0F",  # FULLWIDTH SOLIDUS
    "\uFF3C",  # FULLWIDTH REVERSE SOLIDUS
    "\u29F5",  # REVERSE SOLIDUS OPERATOR
})

_WINDOWS_RESERVED_NAMES: frozenset[str] = frozenset({
    "CON", "PRN", "AUX", "NUL",
    "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
    "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",
})


class UnicodePathError(ValueError):
    """Raised when a path segment fails Unicode or platform filename safety checks."""


def validate_segment_unicode(segment: str) -> str:
    if not segment:
        raise UnicodePathError("Empty path segment is not allowed.")
    for ch in segment:
        if 0xD800 <= ord(ch) <= 0xDFFF:
            raise UnicodePathError("Invalid UTF-16 surrogate character in path.")
        if ord(ch) < 32 or ord(ch) == 127:
            raise UnicodePathError("Control characters are prohibited in path.")
        if ch in _CONFUSABLE_SEPARATORS:
            raise UnicodePathError("Visually confusable separator character rejected.")
    normalized = unicodedata.normalize("NFC", segment)
    if normalized.endswith(" ") or normalized.endswith("."):
        if normalized not in {".", ".."}:
            raise UnicodePathError("Trailing spaces or dots in path segment are rejected.")
    stem = normalized.split(".", 1)[0].upper()
    if stem in _WINDOWS_RESERVED_NAMES:
        raise UnicodePathError(f"Reserved device name '{normalized}' is prohibited.")
    return normalized
