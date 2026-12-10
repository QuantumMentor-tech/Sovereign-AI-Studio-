"""
DeepSeek message, parameter, and usage mapping — Step 42.
Never forwards reasoning content in message history.
"""
from __future__ import annotations
from typing import Any, Optional

from sovereign_backend.providers.deepseek.thinking import (
    ThinkingEffort,
    ThinkingMode,
    apply_deepseek_thinking_config,
    extract_reasoning_tokens,
)
from sovereign_backend.providers.models import (
    NormalizedUsage,
    ProviderError,
    ProviderGenerateRequest,
)

__all__ = ["build_deepseek_payload", "normalize_deepseek_usage"]

_ALLOWED_ROLES = frozenset({"system", "user", "assistant"})


def build_deepseek_payload(
    request: ProviderGenerateRequest,
    *,
    stream: bool,
    thinking_mode: ThinkingMode = "provider-default",
    thinking_effort: Optional[ThinkingEffort] = None,
) -> tuple[dict[str, Any], tuple[str, ...]]:
    messages: list[dict[str, str]] = []
    if request.system_instruction:
        messages.append({"role": "system", "content": request.system_instruction})

    for msg in request.messages:
        if msg.role not in _ALLOWED_ROLES:
            raise ProviderError("provider-invalid-request", f"Unsupported message role: {msg.role}", retryable=False)
        if msg.content_type != "text":
            raise ProviderError("provider-invalid-request", f"Unsupported content type: {msg.content_type}", retryable=False)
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
        warnings.append("top_k is not supported by DeepSeek chat completions and was omitted.")
    if request.stop_sequences:
        payload["stop"] = list(request.stop_sequences[:16])
    if request.response_format == "json-object":
        payload["response_format"] = {"type": "json_object"}

    warnings.extend(
        apply_deepseek_thinking_config(
            payload,
            thinking_mode=thinking_mode,
            thinking_effort=thinking_effort,
        )
    )
    return payload, tuple(warnings)


def normalize_deepseek_usage(
    usage_dict: Any,
    *,
    reasoning_used: bool = False,
) -> NormalizedUsage:
    if not isinstance(usage_dict, dict):
        return NormalizedUsage(
            provider_reported=False,
            extra={"reasoning_used": reasoning_used},
        )
    prompt_tokens = usage_dict.get("prompt_tokens")
    completion_tokens = usage_dict.get("completion_tokens")
    total_tokens = usage_dict.get("total_tokens")
    cached = usage_dict.get("prompt_cache_hit_tokens")
    reasoning_tokens = extract_reasoning_tokens(usage_dict)

    extra: dict[str, int | float | str | bool] = {"reasoning_used": reasoning_used}
    if reasoning_tokens is not None:
        extra["reasoning_tokens"] = reasoning_tokens

    return NormalizedUsage(
        input_tokens=int(prompt_tokens) if isinstance(prompt_tokens, int) else None,
        output_tokens=int(completion_tokens) if isinstance(completion_tokens, int) else None,
        cached_input_tokens=int(cached) if isinstance(cached, int) else None,
        total_tokens=int(total_tokens) if isinstance(total_tokens, int) else None,
        provider_reported=True,
        extra=extra,
    )
