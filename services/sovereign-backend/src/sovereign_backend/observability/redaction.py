"""
Central content redaction and rejection service for Step 50 observability.
Detects and blocks credentials, authorization headers, private keys, local paths,
prompt/response/reasoning content fields, env vars, and raw stack traces.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Literal

RedactionOutcome = Literal["accepted", "accepted-with-redaction", "rejected"]

FORBIDDEN_FIELD_KEYS: frozenset[str] = frozenset({
    "prompt",
    "prompt_text",
    "request_text",
    "response",
    "response_text",
    "output_text",
    "reasoning",
    "reasoning_content",
    "thinking",
    "chain_of_thought",
    "api_key",
    "authorization",
    "auth_header",
    "bearer_token",
    "password",
    "secret",
    "private_key",
    "raw_sql",
    "command",
    "command_line",
    "env",
    "environment_variables",
    "stack_trace",
    "traceback",
    "provider_response_body",
    "file_path",
    "db_path",
    "vault_path",
})

_SECRET_REGEX = re.compile(
    r"(sk-[A-Za-z0-9]{16,}|AIza[0-9A-Za-z\-_]{16,}|Bearer\s+[A-Za-z0-9\-._~+/]+=*|-----BEGIN [A-Z ]*PRIVATE KEY-----)",
    re.IGNORECASE,
)
_PATH_REGEX = re.compile(
    r"([A-Za-z]:\\[^\s\"']+|/(?:Users|home|var|etc|tmp|opt)/[^\s\"']+)"
)


class RedactionRejectedError(ValueError):
    """Raised when observability payload contains forbidden content or secrets."""


@dataclass(frozen=True)
class RedactionResult:
    outcome: RedactionOutcome
    sanitized_text: str
    reason_codes: tuple[str, ...] = ()


def inspect_and_redact_text(text: str, *, reject_on_secret: bool = True) -> RedactionResult:
    reasons: list[str] = []
    if _SECRET_REGEX.search(text):
        if reject_on_secret:
            raise RedactionRejectedError("secret_material_detected")
        reasons.append("secret_redacted")
        text = _SECRET_REGEX.sub("[REDACTED]", text)
    if _PATH_REGEX.search(text):
        if reject_on_secret:
            raise RedactionRejectedError("private_path_detected")
        reasons.append("path_redacted")
        text = _PATH_REGEX.sub("[REDACTED_PATH]", text)
    if reasons:
        return RedactionResult(outcome="accepted-with-redaction", sanitized_text=text, reason_codes=tuple(reasons))
    return RedactionResult(outcome="accepted", sanitized_text=text)


def reject_forbidden_keys(payload: dict[str, Any]) -> None:
    for k, v in payload.items():
        lk = str(k).lower()
        if lk in FORBIDDEN_FIELD_KEYS:
            raise RedactionRejectedError(f"forbidden_field:{lk}")
        if isinstance(v, str):
            inspect_and_redact_text(v, reject_on_secret=True)
        elif isinstance(v, dict):
            reject_forbidden_keys(v)
