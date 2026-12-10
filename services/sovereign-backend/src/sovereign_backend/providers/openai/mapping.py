"""
OpenAI request, response, usage, and content-safety mapping — Step 39.
"""
from __future__ import annotations
from typing import Any

from sovereign_backend.providers.models import (
    NormalizedUsage,
    ProviderContentSafety,
    ProviderGenerateRequest,
)

__all__ = [
    "build_chat_completion_payload",
    "normalize_openai_usage",
    "normalize_openai_content_safety",
]


def build_chat_completion_payload(
    request: ProviderGenerateRequest,
    *,
    stream: bool,
) -> tuple[dict[str, Any], tuple[str, ...]]:
    messages: list[dict[str, str]] = []
    if request.system_instruction:
        messages.append({"role": "system", "content": request.system_instruction})
    for msg in request.messages:
        messages.append({"role": msg.role, "content": msg.content})

    payload: dict[str, Any] = {
        "model": request.model_id,
        "messages": messages,
        "stream": stream,
    }
    if stream:
        payload["stream_options"] = {"include_usage": True}

    warnings: list[str] = []
    if request.maximum_output_tokens is not None:
        payload["max_tokens"] = int(request.maximum_output_tokens)
    if request.temperature is not None:
        payload["temperature"] = float(request.temperature)
    if request.top_p is not None:
        payload["top_p"] = float(request.top_p)
    if request.top_k is not None:
        warnings.append("top_k is not supported by OpenAI chat completions and was omitted.")
    if request.stop_sequences:
        payload["stop"] = list(request.stop_sequences[:4])
        if len(request.stop_sequences) > 4:
            warnings.append("OpenAI supports at most 4 stop sequences; extra sequences were omitted.")
    if request.response_format == "json-object":
        payload["response_format"] = {"type": "json_object"}
    if request.seed is not None:
        payload["seed"] = int(request.seed)

    return payload, tuple(warnings)


def normalize_openai_usage(usage_dict: Any) -> NormalizedUsage:
    if not isinstance(usage_dict, dict):
        return NormalizedUsage(provider_reported=False)
    prompt_tokens = usage_dict.get("prompt_tokens")
    completion_tokens = usage_dict.get("completion_tokens")
    total_tokens = usage_dict.get("total_tokens")
    cached = None
    details = usage_dict.get("prompt_tokens_details")
    if isinstance(details, dict) and isinstance(details.get("cached_tokens"), int):
        cached = details["cached_tokens"]
    return NormalizedUsage(
        input_tokens=int(prompt_tokens) if isinstance(prompt_tokens, int) else None,
        output_tokens=int(completion_tokens) if isinstance(completion_tokens, int) else None,
        cached_input_tokens=cached,
        total_tokens=int(total_tokens) if isinstance(total_tokens, int) else None,
        provider_reported=True,
    )


def normalize_openai_content_safety(
    choice: dict[str, Any] | None,
    *,
    provider_request_id: str | None = None,
) -> ProviderContentSafety:
    if not isinstance(choice, dict):
        return ProviderContentSafety(
            outcome="no-content",
            category="no-content",
            message="OpenAI returned no completion choices.",
            provider_request_id=provider_request_id,
            retryable=False,
        )
    finish_reason = str(choice.get("finish_reason") or "")
    msg = choice.get("message") if isinstance(choice.get("message"), dict) else {}
    refusal = msg.get("refusal") if isinstance(msg, dict) else None
    if refusal:
        return ProviderContentSafety(
            outcome="provider-refusal",
            category="provider-refusal",
            message="OpenAI declined to fulfill the request.",
            provider_request_id=provider_request_id,
            retryable=False,
        )
    if finish_reason == "content_filter":
        return ProviderContentSafety(
            outcome="content-filtered",
            category="content-filtered",
            message="OpenAI content filter blocked part or all of the response.",
            provider_request_id=provider_request_id,
            retryable=False,
        )
    return ProviderContentSafety(outcome="ok", provider_request_id=provider_request_id)
