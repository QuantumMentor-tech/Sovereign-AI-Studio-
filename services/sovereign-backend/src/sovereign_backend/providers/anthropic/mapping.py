"""
Anthropic request, system-instruction, content-block, and usage mapping — Step 40.
"""
from __future__ import annotations
from typing import Any

from sovereign_backend.providers.models import (
    NormalizedUsage,
    ProviderContentSafety,
    ProviderGenerateRequest,
)

__all__ = [
    "build_anthropic_messages_payload",
    "normalize_anthropic_usage",
    "extract_anthropic_text_and_safety",
]


def build_anthropic_messages_payload(
    request: ProviderGenerateRequest,
    *,
    stream: bool,
) -> tuple[dict[str, Any], tuple[str, ...]]:
    system_parts: list[str] = []
    if request.system_instruction:
        system_parts.append(request.system_instruction)

    messages: list[dict[str, str]] = []
    for msg in request.messages:
        if msg.role == "system":
            system_parts.append(msg.content)
        else:
            messages.append({"role": msg.role, "content": msg.content})

    payload: dict[str, Any] = {
        "model": request.model_id,
        "max_tokens": int(request.maximum_output_tokens or 1024),
        "messages": messages,
        "stream": stream,
    }
    if system_parts:
        payload["system"] = "\n\n".join(system_parts)

    warnings: list[str] = []
    if request.temperature is not None:
        payload["temperature"] = float(request.temperature)
    if request.top_p is not None:
        payload["top_p"] = float(request.top_p)
    if request.top_k is not None:
        payload["top_k"] = int(request.top_k)
    if request.stop_sequences:
        payload["stop_sequences"] = list(request.stop_sequences)
    if request.response_format == "json-object":
        warnings.append("Anthropic Messages API does not use response_format=json_object directly; instruct JSON in prompt.")
    if request.seed is not None:
        warnings.append("seed is not supported by Anthropic Messages API and was omitted.")

    return payload, tuple(warnings)


def normalize_anthropic_usage(usage_dict: Any) -> NormalizedUsage:
    if not isinstance(usage_dict, dict):
        return NormalizedUsage(provider_reported=False)
    input_tokens = usage_dict.get("input_tokens")
    output_tokens = usage_dict.get("output_tokens")
    cached = usage_dict.get("cache_read_input_tokens")
    in_val = int(input_tokens) if isinstance(input_tokens, int) else None
    out_val = int(output_tokens) if isinstance(output_tokens, int) else None
    total = (in_val + out_val) if (in_val is not None and out_val is not None) else None
    return NormalizedUsage(
        input_tokens=in_val,
        output_tokens=out_val,
        cached_input_tokens=int(cached) if isinstance(cached, int) else None,
        total_tokens=total,
        provider_reported=True,
    )


def extract_anthropic_text_and_safety(
    data: dict[str, Any],
    *,
    provider_request_id: str | None = None,
) -> tuple[str, str, ProviderContentSafety]:
    stop_reason = str(data.get("stop_reason") or "end_turn")
    if stop_reason == "refusal":
        return (
            "",
            stop_reason,
            ProviderContentSafety(
                outcome="provider-refusal",
                category="provider-refusal",
                message="Anthropic declined to fulfill the request.",
                provider_request_id=provider_request_id,
                retryable=False,
            ),
        )

    blocks = data.get("content")
    text_parts: list[str] = []
    if isinstance(blocks, list):
        for block in blocks:
            if isinstance(block, dict) and block.get("type") == "text" and isinstance(block.get("text"), str):
                text_parts.append(block["text"])
            # Ignore thinking/redacted_thinking blocks so hidden chain-of-thought is never persisted or returned

    text = "".join(text_parts)
    if not text and stop_reason != "end_turn":
        return (
            "",
            stop_reason,
            ProviderContentSafety(
                outcome="no-content",
                category="no-content",
                message="Anthropic returned no text content.",
                provider_request_id=provider_request_id,
                retryable=False,
            ),
        )
    return text, stop_reason, ProviderContentSafety(outcome="ok", provider_request_id=provider_request_id)
