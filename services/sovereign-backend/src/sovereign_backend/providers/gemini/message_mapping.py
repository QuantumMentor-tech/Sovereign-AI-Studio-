"""
Gemini message-role and system-instruction mapping — Step 41.
Rejects unsupported roles or non-text content. Never serializes internal Sovereign metadata.
"""
from __future__ import annotations
from typing import Any

from sovereign_backend.providers.models import ProviderError, ProviderGenerateRequest

__all__ = ["build_gemini_contents_and_system"]

_ALLOWED_ROLES = frozenset({"system", "user", "assistant"})


def build_gemini_contents_and_system(
    request: ProviderGenerateRequest,
) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
    system_parts: list[str] = []
    if request.system_instruction:
        system_parts.append(request.system_instruction)

    contents: list[dict[str, Any]] = []
    for msg in request.messages:
        if msg.role not in _ALLOWED_ROLES:
            raise ProviderError(
                "provider-invalid-request",
                f"Unsupported message role for Google Gemini: {msg.role}",
                retryable=False,
            )
        if msg.content_type != "text":
            raise ProviderError(
                "provider-invalid-request",
                f"Unsupported content type for Google Gemini: {msg.content_type}",
                retryable=False,
            )
        if msg.role == "system":
            system_parts.append(msg.content)
        elif msg.role == "user":
            contents.append({"role": "user", "parts": [{"text": msg.content}]})
        elif msg.role == "assistant":
            contents.append({"role": "model", "parts": [{"text": msg.content}]})

    if not contents:
        raise ProviderError(
            "provider-invalid-request",
            "At least one user or assistant message is required for Google Gemini.",
            retryable=False,
        )

    system_instruction = (
        {"parts": [{"text": "\n\n".join(system_parts)}]}
        if system_parts
        else None
    )
    return contents, system_instruction
