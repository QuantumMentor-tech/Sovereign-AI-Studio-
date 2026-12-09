"""
Prompt template and text safety validation — Step 35.
Enforces character limits, control-character bans, and rejects executable template syntax.
"""
from __future__ import annotations
import re

__all__ = [
    "VALID_TEMPLATE_KINDS",
    "VALID_TEMPLATE_STATUSES",
    "MAX_TEMPLATE_NAME",
    "MAX_TEMPLATE_DESCRIPTION",
    "MAX_TEMPLATE_CONTENT",
    "validate_safe_text",
    "validate_template_kind",
    "validate_template_name",
    "validate_template_description",
    "validate_template_content",
]

VALID_TEMPLATE_KINDS = ("system", "instruction", "user")
VALID_TEMPLATE_STATUSES = ("active", "archived")

MAX_TEMPLATE_NAME = 120
MAX_TEMPLATE_DESCRIPTION = 2_000
MAX_TEMPLATE_CONTENT = 16_000

# Reject executable template expressions, shell interpolation, and script tags.
_FORBIDDEN_EXPRESSION_PATTERNS = (
    re.compile(r"\{\{.*?\}\}", re.DOTALL),
    re.compile(r"<%.*?%>", re.DOTALL),
    re.compile(r"\$\{[^}]*\}"),
    re.compile(r"\$\([^)]*\)"),
    re.compile(r"<\s*script\b", re.IGNORECASE),
    re.compile(r"\b(?:__import__|eval|exec)\s*\("),
)


def validate_safe_text(text: str, field_name: str, max_len: int, *, min_len: int = 0) -> str:
    """Validate text has no NUL, forbidden control chars, or disallowed length."""
    if "\x00" in text:
        raise ValueError(f"{field_name} must not contain NUL characters")
    for ch in text:
        code = ord(ch)
        if (code < 0x20 and ch not in ("\n", "\r", "\t")) or code == 0x7F:
            raise ValueError(f"{field_name} contains disallowed control character")
    if len(text) < min_len or len(text) > max_len:
        raise ValueError(f"{field_name} must be {min_len}–{max_len} characters")
    return text


def validate_template_kind(kind: str) -> str:
    if kind not in VALID_TEMPLATE_KINDS:
        raise ValueError(f"template_kind must be one of {VALID_TEMPLATE_KINDS}")
    return kind


def validate_template_name(name: str) -> str:
    cleaned = name.strip()
    return validate_safe_text(cleaned, "Template name", MAX_TEMPLATE_NAME, min_len=1)


def validate_template_description(description: str | None) -> str | None:
    if description is None:
        return None
    return validate_safe_text(description.strip(), "Template description", MAX_TEMPLATE_DESCRIPTION, min_len=0)


def validate_template_content(content: str) -> str:
    validate_safe_text(content, "Template content", MAX_TEMPLATE_CONTENT, min_len=1)
    if not content.strip():
        raise ValueError("Template content must not be blank")
    for pattern in _FORBIDDEN_EXPRESSION_PATTERNS:
        if pattern.search(content):
            raise ValueError("Template content must be a plain text fragment without executable expressions")
    return content
