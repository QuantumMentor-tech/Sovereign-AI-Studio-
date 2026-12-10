"""
OpenAI Provider Adapter implementing BaseProviderAdapter — Step 39.
"""
from __future__ import annotations
import time
from datetime import datetime, timezone
from typing import Callable, Optional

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
from sovereign_backend.providers.openai.mapping import (
    build_chat_completion_payload,
    normalize_openai_content_safety,
    normalize_openai_usage,
)
from sovereign_backend.providers.openai.transport import (
    OPENAI_API_VERSION,
    OPENAI_OFFICIAL_ORIGIN,
    OpenAITransport,
)

__all__ = ["OpenAIProviderAdapter"]

_CATALOG_TTL_SECONDS = 15 * 60
_MAX_CATALOG_ENTRIES = 500


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class OpenAIProviderAdapter(BaseProviderAdapter):
    provider_id = "openai"
    display_name = "OpenAI"
    api_surface_version = OPENAI_API_VERSION
    capabilities = ProviderCapabilities(
        text_generation=True,
        streaming_text_generation=True,
        model_discovery=True,
        system_instructions=True,
        usage_metadata=True,
        json_output_when_supported=True,
    )
    allowed_origins = (OPENAI_OFFICIAL_ORIGIN,)

    def __init__(self, transport: Optional[OpenAITransport] = None) -> None:
        self._transport = transport or OpenAITransport()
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
                raise ProviderError("provider-protocol-error", "OpenAI models response missing data list.")
            self._catalog_revision += 1
            discovered_at = _now()
            models: list[NormalizedProviderModel] = []
            for entry in items[:_MAX_CATALOG_ENTRIES]:
                if not isinstance(entry, dict):
                    continue
                mid = str(entry.get("id") or "").strip()
                if not mid:
                    continue
                models.append(
                    NormalizedProviderModel(
                        provider_id=self.provider_id,
                        provider_model_id=mid,
                        display_name=mid,
                        description=None,
                        input_token_limit=None,
                        output_token_limit=None,
                        supported_generation_modes=("text",),
                        streaming_supported=True,
                        system_instruction_supported=True,
                        json_output_supported=True,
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
        payload, warnings = build_chat_completion_payload(request, stream=False)
        data, req_id = self._transport.post_json("/v1/chat/completions", credential, payload)

        choices = data.get("choices")
        first_choice = choices[0] if isinstance(choices, list) and choices else None
        safety = normalize_openai_content_safety(first_choice, provider_request_id=req_id)
        if safety.outcome in ("content-filtered", "provider-refusal"):
            raise ProviderError(
                "provider-content-blocked",
                safety.message or "OpenAI blocked the response.",
                retryable=False,
                provider_request_id=req_id,
            )

        text = ""
        finish_reason = "stop"
        if isinstance(first_choice, dict):
            finish_reason = str(first_choice.get("finish_reason") or "stop")
            msg = first_choice.get("message")
            if isinstance(msg, dict) and isinstance(msg.get("content"), str):
                text = msg["content"]

        usage = normalize_openai_usage(data.get("usage"))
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
        payload, warnings = build_chat_completion_payload(request, stream=True)
        seq = 1
        on_event(ProviderStreamEvent(event_type="started", sequence=seq))

        chunks: list[str] = []
        total_bytes = 0
        max_assembled_bytes = 1024 * 1024  # 1 MiB
        latest_usage = NormalizedUsage(provider_reported=False)
        finish_reason = "stop"
        req_id_holder: list[Optional[str]] = [None]

        def _on_frame(frame: dict) -> None:
            nonlocal seq, total_bytes, latest_usage, finish_reason
            if isinstance(frame.get("usage"), dict):
                latest_usage = normalize_openai_usage(frame["usage"])
                seq += 1
                on_event(ProviderStreamEvent(event_type="usage", sequence=seq, usage=latest_usage))
            choices = frame.get("choices")
            if isinstance(choices, list) and choices and isinstance(choices[0], dict):
                ch = choices[0]
                if ch.get("finish_reason"):
                    finish_reason = str(ch["finish_reason"])
                if finish_reason == "content_filter":
                    raise ProviderError("provider-content-blocked", "OpenAI content filter triggered.", retryable=False)
                delta = ch.get("delta")
                if isinstance(delta, dict) and isinstance(delta.get("content"), str) and delta["content"]:
                    text_delta = delta["content"]
                    total_bytes += len(text_delta.encode("utf-8"))
                    if total_bytes > max_assembled_bytes:
                        raise ProviderError("provider-response-too-large", "Assembled OpenAI stream exceeded 1 MiB.", retryable=False)
                    chunks.append(text_delta)
                    seq += 1
                    on_event(ProviderStreamEvent(event_type="delta", sequence=seq, text_delta=text_delta))

        req_id_holder[0] = self._transport.post_sse(
            "/v1/chat/completions",
            credential,
            payload,
            cancellation,
            _on_frame,
        )
        seq += 1
        on_event(ProviderStreamEvent(event_type="completed", sequence=seq, finish_reason=finish_reason, usage=latest_usage))
        duration_ms = int((time.perf_counter() - start) * 1000)
        return ProviderGenerateResponse(
            provider_id=self.provider_id,
            model_id=request.model_id,
            text="".join(chunks),
            finish_reason=finish_reason,
            usage=latest_usage,
            content_safety=ProviderContentSafety(outcome="ok", provider_request_id=req_id_holder[0]),
            provider_request_id=req_id_holder[0],
            duration_ms=duration_ms,
            compatibility_warnings=warnings,
        )
