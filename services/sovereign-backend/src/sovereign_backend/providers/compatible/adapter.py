"""
Constrained OpenAI-compatible provider adapter — Step 42.
Enforces strict field allowlists, single-choice normalization, and model allowlists.
"""
from __future__ import annotations
import time
from typing import Any, Callable, Optional

from sovereign_backend.providers.cancellation import ProviderCancellationToken
from sovereign_backend.providers.compatible.models import ALLOWED_REQUEST_FIELDS
from sovereign_backend.providers.compatible.streaming import CompatibleStreamAccumulator
from sovereign_backend.providers.compatible.transport import CompatibleTransport
from sovereign_backend.providers.models import (
    NormalizedProviderModel,
    NormalizedUsage,
    ProviderContentSafety,
    ProviderError,
    ProviderGenerateRequest,
    ProviderGenerateResponse,
    ProviderStreamEvent,
)

__all__ = ["CompatibleProviderAdapter", "build_compatible_payload"]


def build_compatible_payload(
    request: ProviderGenerateRequest,
    *,
    stream: bool,
) -> dict[str, Any]:
    messages: list[dict[str, str]] = []
    if request.system_instruction:
        messages.append({"role": "system", "content": request.system_instruction})
    for msg in request.messages:
        if msg.role not in ("system", "user", "assistant"):
            raise ProviderError("provider-invalid-request", f"Unsupported message role: {msg.role}", retryable=False)
        if msg.content_type != "text":
            raise ProviderError("provider-invalid-request", f"Unsupported content type: {msg.content_type}", retryable=False)
        messages.append({"role": msg.role, "content": msg.content})

    payload: dict[str, Any] = {
        "model": request.model_id,
        "messages": messages,
        "stream": stream,
    }
    if request.maximum_output_tokens is not None:
        payload["max_tokens"] = int(request.maximum_output_tokens)
    if request.temperature is not None:
        payload["temperature"] = float(request.temperature)
    if request.top_p is not None:
        payload["top_p"] = float(request.top_p)
    if request.stop_sequences:
        payload["stop"] = list(request.stop_sequences[:4])
    if request.seed is not None:
        payload["seed"] = int(request.seed)
    if request.response_format == "json-object":
        payload["response_format"] = {"type": "json_object"}

    # Strict allowlist guard
    for k in payload:
        if k not in ALLOWED_REQUEST_FIELDS:
            raise ProviderError("provider-invalid-request", f"Disallowed request field: {k}", retryable=False)
    return payload


class CompatibleProviderAdapter:
    def __init__(self, transport: Optional[CompatibleTransport] = None) -> None:
        self._transport = transport or CompatibleTransport()

    def list_models(self, provider_id: str, base_url: str, credential: str) -> list[NormalizedProviderModel]:
        data, _ = self._transport.get_models(base_url, credential)
        items = data.get("data")
        if not isinstance(items, list):
            raise ProviderError("provider-protocol-error", "Compatible provider models response missing data list.", retryable=False)
        models: list[NormalizedProviderModel] = []
        for entry in items[:500]:
            if not isinstance(entry, dict):
                continue
            mid = str(entry.get("id") or "").strip()
            if not mid or len(mid) > 256 or any(ord(c) < 32 for c in mid):
                continue
            models.append(
                NormalizedProviderModel(
                    provider_id=provider_id,
                    provider_model_id=mid,
                    display_name=mid,
                    supported_generation_modes=("chat",),
                    streaming_supported=True,
                    system_instruction_supported=True,
                    json_output_supported=True,
                    status="active",
                )
            )
        return models

    def generate(
        self,
        base_url: str,
        request: ProviderGenerateRequest,
        credential: str,
        cancellation: ProviderCancellationToken,
    ) -> ProviderGenerateResponse:
        if cancellation.is_cancelled():
            raise ProviderError("provider-stream-interrupted", "Request cancelled.", retryable=False)
        start = time.perf_counter()
        payload = build_compatible_payload(request, stream=False)
        data, req_id = self._transport.post_chat_completions(base_url, credential, payload)

        choices = data.get("choices")
        if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
            raise ProviderError(
                "provider-protocol-error",
                "Compatible provider returned missing or unexpected multiple choices.",
                retryable=False,
                provider_request_id=req_id,
            )
        first = choices[0]
        finish_reason = str(first.get("finish_reason") or "stop")
        if finish_reason == "content_filter":
            raise ProviderError("provider-content-blocked", "Compatible provider filtered content.", retryable=False, provider_request_id=req_id)

        msg = first.get("message")
        if not isinstance(msg, dict) or not isinstance(msg.get("content"), str):
            raise ProviderError("provider-protocol-error", "Compatible provider response missing message text.", retryable=False, provider_request_id=req_id)

        usage_d = data.get("usage")
        usage = NormalizedUsage(
            input_tokens=usage_d.get("prompt_tokens") if isinstance(usage_d, dict) and isinstance(usage_d.get("prompt_tokens"), int) else None,
            output_tokens=usage_d.get("completion_tokens") if isinstance(usage_d, dict) and isinstance(usage_d.get("completion_tokens"), int) else None,
            total_tokens=usage_d.get("total_tokens") if isinstance(usage_d, dict) and isinstance(usage_d.get("total_tokens"), int) else None,
            provider_reported=isinstance(usage_d, dict),
        )
        duration_ms = int((time.perf_counter() - start) * 1000)
        return ProviderGenerateResponse(
            provider_id=request.provider_id,
            model_id=request.model_id,
            text=msg["content"],
            finish_reason=finish_reason,
            usage=usage,
            content_safety=ProviderContentSafety(outcome="ok", provider_request_id=req_id),
            provider_request_id=req_id,
            duration_ms=duration_ms,
        )

    def generate_stream(
        self,
        base_url: str,
        request: ProviderGenerateRequest,
        credential: str,
        cancellation: ProviderCancellationToken,
        on_event: Callable[[ProviderStreamEvent], None],
    ) -> ProviderGenerateResponse:
        start = time.perf_counter()
        payload = build_compatible_payload(request, stream=True)
        accumulator = CompatibleStreamAccumulator(on_event)
        req_id = self._transport.post_chat_completions_sse(
            base_url,
            credential,
            payload,
            cancellation,
            accumulator.handle_frame,
        )
        assembled = accumulator.finalize()
        duration_ms = int((time.perf_counter() - start) * 1000)
        return ProviderGenerateResponse(
            provider_id=request.provider_id,
            model_id=request.model_id,
            text=assembled,
            finish_reason=accumulator.finish_reason,
            usage=accumulator.latest_usage,
            content_safety=ProviderContentSafety(outcome="ok", provider_request_id=req_id),
            provider_request_id=req_id,
            duration_ms=duration_ms,
        )
