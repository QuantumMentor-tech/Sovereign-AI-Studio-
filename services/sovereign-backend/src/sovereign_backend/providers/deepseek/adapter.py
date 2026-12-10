"""
DeepSeek Provider Adapter implementing BaseProviderAdapter — Step 42.
Discards reasoning_content immediately after parsing; returns final answer only.
"""
from __future__ import annotations
import time
from datetime import datetime, timezone
from typing import Callable, Optional

from sovereign_backend.providers.base import BaseProviderAdapter
from sovereign_backend.providers.cancellation import ProviderCancellationToken
from sovereign_backend.providers.deepseek.message_mapping import (
    build_deepseek_payload,
    normalize_deepseek_usage,
)
from sovereign_backend.providers.deepseek.model_catalog import DeepSeekModelCatalog
from sovereign_backend.providers.deepseek.streaming import DeepSeekStreamAccumulator
from sovereign_backend.providers.deepseek.thinking import ThinkingEffort, ThinkingMode
from sovereign_backend.providers.deepseek.transport import (
    DEEPSEEK_API_VERSION,
    DEEPSEEK_OFFICIAL_ORIGIN,
    DeepSeekTransport,
)
from sovereign_backend.providers.models import (
    NormalizedProviderModel,
    ProviderCapabilities,
    ProviderContentSafety,
    ProviderError,
    ProviderGenerateRequest,
    ProviderGenerateResponse,
    ProviderProbeResult,
    ProviderStreamEvent,
)

__all__ = ["DeepSeekProviderAdapter"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class DeepSeekProviderAdapter(BaseProviderAdapter):
    provider_id = "deepseek"
    display_name = "DeepSeek"
    api_surface_version = DEEPSEEK_API_VERSION
    capabilities = ProviderCapabilities(
        text_generation=True,
        streaming_text_generation=True,
        model_discovery=True,
        system_instructions=True,
        usage_metadata=True,
        json_output_when_supported=True,
    )
    allowed_origins = (DEEPSEEK_OFFICIAL_ORIGIN,)

    def __init__(
        self,
        transport: Optional[DeepSeekTransport] = None,
        *,
        default_thinking_mode: ThinkingMode = "provider-default",
        default_thinking_effort: Optional[ThinkingEffort] = None,
    ) -> None:
        self._transport = transport or DeepSeekTransport()
        self._catalog = DeepSeekModelCatalog()
        self._default_thinking_mode: ThinkingMode = default_thinking_mode
        self._default_thinking_effort = default_thinking_effort

    def probe(self, credential: str) -> ProviderProbeResult:
        try:
            self._transport.get_models(credential)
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
        return self._catalog.list_models(
            lambda: self._transport.get_models(credential)[0],
            force_refresh=force_refresh,
        )

    def generate(
        self,
        request: ProviderGenerateRequest,
        credential: str,
        cancellation: ProviderCancellationToken,
        *,
        thinking_mode: Optional[ThinkingMode] = None,
        thinking_effort: Optional[ThinkingEffort] = None,
    ) -> ProviderGenerateResponse:
        if cancellation.is_cancelled():
            raise ProviderError("provider-stream-interrupted", "Request cancelled.", retryable=False)

        start = time.perf_counter()
        payload, warnings = build_deepseek_payload(
            request,
            stream=False,
            thinking_mode=thinking_mode or self._default_thinking_mode,
            thinking_effort=thinking_effort or self._default_thinking_effort,
        )
        data, req_id = self._transport.post_chat_completions(credential, payload)

        choices = data.get("choices")
        first = choices[0] if isinstance(choices, list) and choices else None
        text = ""
        finish_reason = "stop"
        reasoning_used = False

        if isinstance(first, dict):
            finish_reason = str(first.get("finish_reason") or "stop")
            msg = first.get("message")
            if isinstance(msg, dict):
                # Detect reasoning_content and discard immediately — never store, log, or return
                if isinstance(msg.get("reasoning_content"), str) and msg["reasoning_content"]:
                    reasoning_used = True
                if isinstance(msg.get("content"), str):
                    text = msg["content"]

        usage = normalize_deepseek_usage(data.get("usage"), reasoning_used=reasoning_used)
        duration_ms = int((time.perf_counter() - start) * 1000)
        return ProviderGenerateResponse(
            provider_id=self.provider_id,
            model_id=request.model_id,
            text=text,
            finish_reason=finish_reason,
            usage=usage,
            content_safety=ProviderContentSafety(outcome="ok", provider_request_id=req_id),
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
        *,
        thinking_mode: Optional[ThinkingMode] = None,
        thinking_effort: Optional[ThinkingEffort] = None,
    ) -> ProviderGenerateResponse:
        start = time.perf_counter()
        payload, warnings = build_deepseek_payload(
            request,
            stream=True,
            thinking_mode=thinking_mode or self._default_thinking_mode,
            thinking_effort=thinking_effort or self._default_thinking_effort,
        )
        accumulator = DeepSeekStreamAccumulator(on_event)
        req_id = self._transport.post_chat_completions_sse(
            credential,
            payload,
            cancellation,
            accumulator.handle_frame,
        )
        assembled = accumulator.finalize()
        duration_ms = int((time.perf_counter() - start) * 1000)
        return ProviderGenerateResponse(
            provider_id=self.provider_id,
            model_id=request.model_id,
            text=assembled,
            finish_reason=accumulator.finish_reason,
            usage=accumulator.latest_usage,
            content_safety=ProviderContentSafety(outcome="ok", provider_request_id=req_id),
            provider_request_id=req_id,
            duration_ms=duration_ms,
            compatibility_warnings=warnings,
        )
