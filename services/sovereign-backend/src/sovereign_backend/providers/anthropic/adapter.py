"""
Anthropic Provider Adapter implementing BaseProviderAdapter — Step 40.
"""
from __future__ import annotations
import time
from datetime import datetime, timezone
from typing import Callable, Optional

from sovereign_backend.providers.anthropic.mapping import (
    build_anthropic_messages_payload,
    extract_anthropic_text_and_safety,
    normalize_anthropic_usage,
)
from sovereign_backend.providers.anthropic.transport import (
    ANTHROPIC_API_VERSION,
    ANTHROPIC_OFFICIAL_ORIGIN,
    AnthropicTransport,
)
from sovereign_backend.providers.base import BaseProviderAdapter
from sovereign_backend.providers.cancellation import ProviderCancellationToken
from sovereign_backend.providers.models import (
    NormalizedProviderModel,
    NormalizedUsage,
    ProviderCapabilities,
    ProviderContentSafety,
    ProviderError,
    ProviderGenerateRequest,
    ProviderGenerateResponse,
    ProviderProbeResult,
    ProviderStreamEvent,
)

__all__ = ["AnthropicProviderAdapter"]

_CATALOG_TTL_SECONDS = 15 * 60
_MAX_CATALOG_ENTRIES = 500


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class AnthropicProviderAdapter(BaseProviderAdapter):
    provider_id = "anthropic"
    display_name = "Anthropic"
    api_surface_version = ANTHROPIC_API_VERSION
    capabilities = ProviderCapabilities(
        text_generation=True,
        streaming_text_generation=True,
        model_discovery=True,
        system_instructions=True,
        usage_metadata=True,
        json_output_when_supported=False,
    )
    allowed_origins = (ANTHROPIC_OFFICIAL_ORIGIN,)

    def __init__(self, transport: Optional[AnthropicTransport] = None) -> None:
        self._transport = transport or AnthropicTransport()
        self._cached_models: list[NormalizedProviderModel] = []
        self._cache_expires_at: float = 0.0
        self._catalog_revision: int = 0

    def probe(self, credential: str) -> ProviderProbeResult:
        try:
            self._transport.get_json("/v1/models", credential)
            return ProviderProbeResult(
                provider_id=self.provider_id,
                availability_state="available",
                api_surface_version=self.api_surface_version,
                probed_at=_now(),
            )
        except ProviderError as err:
            state = "rate-limited" if err.category == "provider-rate-limited" else "unavailable"
            return ProviderProbeResult(
                provider_id=self.provider_id,
                availability_state=state,
                api_surface_version=self.api_surface_version,
                error_category=err.category,
                safe_message=err.safe_message,
                probed_at=_now(),
            )

    def list_models(
        self,
        credential: str,
        *,
        force_refresh: bool = False,
    ) -> list[NormalizedProviderModel]:
        now_mono = time.monotonic()
        if not force_refresh and self._cached_models and now_mono < self._cache_expires_at:
            return list(self._cached_models)

        try:
            data, _ = self._transport.get_json("/v1/models", credential)
            items = data.get("data")
            if not isinstance(items, list):
                raise ProviderError("provider-protocol-error", "Anthropic models response missing data list.")
            self._catalog_revision += 1
            discovered_at = _now()
            models: list[NormalizedProviderModel] = []
            for entry in items[:_MAX_CATALOG_ENTRIES]:
                if not isinstance(entry, dict):
                    continue
                mid = str(entry.get("id") or "").strip()
                if not mid:
                    continue
                display_name = str(entry.get("display_name") or mid)
                models.append(
                    NormalizedProviderModel(
                        provider_id=self.provider_id,
                        provider_model_id=mid,
                        display_name=display_name,
                        description=None,
                        input_token_limit=None,
                        output_token_limit=None,
                        supported_generation_modes=("text",),
                        streaming_supported=True,
                        system_instruction_supported=True,
                        json_output_supported=False,
                        status="active",
                        catalog_revision=self._catalog_revision,
                        discovered_at=discovered_at,
                    )
                )
            self._cached_models = models
            self._cache_expires_at = now_mono + _CATALOG_TTL_SECONDS
            return list(models)
        except ProviderError:
            if self._cached_models:
                return [
                    NormalizedProviderModel(
                        provider_id=m.provider_id,
                        provider_model_id=m.provider_model_id,
                        display_name=m.display_name,
                        description=m.description,
                        input_token_limit=m.input_token_limit,
                        output_token_limit=m.output_token_limit,
                        supported_generation_modes=m.supported_generation_modes,
                        streaming_supported=m.streaming_supported,
                        system_instruction_supported=m.system_instruction_supported,
                        json_output_supported=m.json_output_supported,
                        status="stale",
                        catalog_revision=m.catalog_revision,
                        discovered_at=m.discovered_at,
                    )
                    for m in self._cached_models
                ]
            raise

    def generate(
        self,
        request: ProviderGenerateRequest,
        credential: str,
        cancellation: ProviderCancellationToken,
    ) -> ProviderGenerateResponse:
        if cancellation.is_cancelled():
            raise ProviderError("provider-stream-interrupted", "Request cancelled.", retryable=False)
        start = time.perf_counter()
        payload, warnings = build_anthropic_messages_payload(request, stream=False)
        data, req_id = self._transport.post_json("/v1/messages", credential, payload)
        text, finish_reason, safety = extract_anthropic_text_and_safety(data, provider_request_id=req_id)
        if safety.outcome == "provider-refusal":
            raise ProviderError(
                "provider-content-blocked",
                safety.message or "Anthropic declined the request.",
                retryable=False,
                provider_request_id=req_id,
            )
        usage = normalize_anthropic_usage(data.get("usage"))
        duration_ms = int((time.perf_counter() - start) * 1000)
        return ProviderGenerateResponse(
            provider_id=self.provider_id,
            model_id=request.model_id,
            text=text,
            finish_reason=finish_reason,
            usage=usage,
            content_safety=safety,
            provider_request_id=req_id,
            duration_ms=duration_ms,
            compatibility_warnings=warnings,
        )

    def generate_stream(
        self,
        request: ProviderGenerateRequest,
        credential: str,
        cancellation: ProviderCancellationToken,
        on_event: Callable[[ProviderStreamEvent], None],
    ) -> ProviderGenerateResponse:
        start = time.perf_counter()
        payload, warnings = build_anthropic_messages_payload(request, stream=True)
        seq = 1
        on_event(ProviderStreamEvent(event_type="started", sequence=seq))

        chunks: list[str] = []
        total_bytes = 0
        max_assembled_bytes = 1024 * 1024  # 1 MiB
        in_tokens: Optional[int] = None
        out_tokens: Optional[int] = None
        cached_tokens: Optional[int] = None
        finish_reason = "end_turn"
        req_id_holder: list[Optional[str]] = [None]

        def _on_frame(evt_type: str, frame: dict) -> None:
            nonlocal seq, total_bytes, in_tokens, out_tokens, cached_tokens, finish_reason
            if evt_type == "message_start":
                msg = frame.get("message")
                if isinstance(msg, dict) and isinstance(msg.get("usage"), dict):
                    u = normalize_anthropic_usage(msg["usage"])
                    in_tokens = u.input_tokens
                    cached_tokens = u.cached_input_tokens
            elif evt_type == "content_block_delta":
                delta = frame.get("delta")
                if isinstance(delta, dict) and delta.get("type") == "text_delta":
                    text_delta = delta.get("text")
                    if isinstance(text_delta, str) and text_delta:
                        total_bytes += len(text_delta.encode("utf-8"))
                        if total_bytes > max_assembled_bytes:
                            raise ProviderError("provider-response-too-large", "Assembled Anthropic stream exceeded 1 MiB.", retryable=False)
                        chunks.append(text_delta)
                        seq += 1
                        on_event(ProviderStreamEvent(event_type="delta", sequence=seq, text_delta=text_delta))
            elif evt_type == "message_delta":
                delta = frame.get("delta")
                if isinstance(delta, dict) and delta.get("stop_reason"):
                    finish_reason = str(delta["stop_reason"])
                    if finish_reason == "refusal":
                        raise ProviderError("provider-content-blocked", "Anthropic refused the request.", retryable=False)
                usage_d = frame.get("usage")
                if isinstance(usage_d, dict) and isinstance(usage_d.get("output_tokens"), int):
                    out_tokens = usage_d["output_tokens"]

        req_id_holder[0] = self._transport.post_sse(
            "/v1/messages",
            credential,
            payload,
            cancellation,
            _on_frame,
        )
        total = (in_tokens + out_tokens) if (in_tokens is not None and out_tokens is not None) else None
        final_usage = NormalizedUsage(
            input_tokens=in_tokens,
            output_tokens=out_tokens,
            cached_input_tokens=cached_tokens,
            total_tokens=total,
            provider_reported=(in_tokens is not None or out_tokens is not None),
        )
        seq += 1
        on_event(ProviderStreamEvent(event_type="usage", sequence=seq, usage=final_usage))
        seq += 1
        on_event(ProviderStreamEvent(event_type="completed", sequence=seq, finish_reason=finish_reason, usage=final_usage))

        duration_ms = int((time.perf_counter() - start) * 1000)
        return ProviderGenerateResponse(
            provider_id=self.provider_id,
            model_id=request.model_id,
            text="".join(chunks),
            finish_reason=finish_reason,
            usage=final_usage,
            content_safety=ProviderContentSafety(outcome="ok", provider_request_id=req_id_holder[0]),
            provider_request_id=req_id_holder[0],
            duration_ms=duration_ms,
            compatibility_warnings=warnings,
        )
