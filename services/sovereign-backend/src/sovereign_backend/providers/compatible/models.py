"""
Compatible OpenAI-format provider domain models — Step 42.
Never stores plaintext credentials, resolved IP addresses, or custom headers/bodies.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal, Optional

__all__ = [
    "COMPATIBLE_FIXED_PATHS",
    "ALLOWED_REQUEST_FIELDS",
    "CompatibleProviderStatus",
    "CompatibleModelAllowlistEntry",
    "CompatibleProviderRecord",
]

COMPATIBLE_FIXED_PATHS: tuple[str, str] = ("/v1/models", "/v1/chat/completions")

ALLOWED_REQUEST_FIELDS: frozenset[str] = frozenset({
    "model",
    "messages",
    "stream",
    "max_tokens",
    "temperature",
    "top_p",
    "stop",
    "seed",
    "response_format",
})

CompatibleProviderStatus = Literal["active", "archived"]


@dataclass(frozen=True)
class CompatibleModelAllowlistEntry:
    allowlist_id: str
    compatible_provider_id: str
    model_id: str
    enabled: bool
    status: str
    created_at: str
    updated_at: str


@dataclass(frozen=True)
class CompatibleProviderRecord:
    compatible_provider_id: str
    display_name: str
    base_url: str
    hostname: str
    enabled: bool
    credential_configured: bool
    availability_state: str
    last_probe_at: Optional[str]
    last_probe_error_code: Optional[str]
    status: CompatibleProviderStatus
    revision: int
    created_at: str
    updated_at: str
    archived_at: Optional[str] = None
    allowlist: tuple[CompatibleModelAllowlistEntry, ...] = field(default_factory=tuple)
