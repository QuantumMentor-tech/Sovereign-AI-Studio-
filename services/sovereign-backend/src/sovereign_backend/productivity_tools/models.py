"""
Domain models and vocabularies for Step 56: Productivity Tools.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

FORMAT_CAPABILITY_STATES: frozenset[str] = frozenset({
    "available",
    "read-only",
    "write-proposal",
    "metadata-only",
    "unavailable",
    "invalid",
    "disabled",
})


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class FormatCapabilityRecord:
    format_id: str
    category: str
    capability_state: str
    parser_name: str
    supports_read: bool
    supports_write_proposal: bool
    policy_version: str

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "format_id": self.format_id,
            "category": self.category,
            "capability_state": self.capability_state,
            "parser_name": self.parser_name,
            "supports_read": self.supports_read,
            "supports_write_proposal": self.supports_write_proposal,
            "policy_version": self.policy_version,
        }


@dataclass(frozen=True)
class FormatDetectionResult:
    declared_format: str
    detected_format: str
    format_match: bool
    capability_state: str
    safe_warning_codes: list[str] = field(default_factory=list)

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "declared_format": self.declared_format,
            "detected_format": self.detected_format,
            "format_match": self.format_match,
            "capability_state": self.capability_state,
            "safe_warning_codes": list(self.safe_warning_codes),
        }
