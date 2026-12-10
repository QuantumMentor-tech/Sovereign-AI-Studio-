"""
Google Gemini Provider Adapter implementing BaseProviderAdapter — Step 41.
"""
from __future__ import annotations
import json
import time
from datetime import datetime, timezone
from typing import Any, Callable, Optional

from sovereign_backend.providers.base import BaseProviderAdapter
from sovereign_backend.providers.cancellation import ProviderCancellationToken
from sovereign_backend.providers.gemini.content_safety import normalize_gemini_content_safety
from sovereign_backend.providers.gemini.message_mapping import build_gemini_contents_and_system
from sovereign_backend.providers.gemini.model_catalog import GeminiModelCatalog
from sovereign_backend.providers.gemini.models import (
    GEMINI_API_VERSION,
    GEMINI_DISPLAY_NAME,
    GEMINI_PROVIDER_ID,
)
from sovereign_backend.providers.gemini.parameter_mapping import (
    build_gemini_generation_config,
    normalize_gemini_usage,
)
from sovereign_backend.providers.gemini.streaming import (
    GeminiStreamAccumulator,
    extract_gemini_text_from_response,
)
from sovereign_backend.providers.gemini.transport import GEMINI_OFFICIAL_ORIGIN, GeminiTransport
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

__all__ = ["GoogleGeminiProviderAdapter"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class GoogleGeminiProviderAdapter(BaseProviderAdapter):
    provider_id = GEMINI_PROVIDER_ID
    display_name = GEMINI_DISPLAY_NAME
    api_surface_version = GEMINI_API_VERSION
    capabilities = ProviderCapabilities(
        text_generation=True,
        streaming_text_generation=True,
        model_discovery=True,
        system_instructions=True,
        usage_metadata=True,
        json_output_when_supported=True,
    )
    allowed_origins = (GEMINI_OFFICIAL_ORIGIN,)

    def __init__(self, transport: Optional[GeminiTransport] = None) -> None:
        self._transport = transport or GeminiTransport()
        self._catalog = GeminiModelCatalog()

    @property
    def catalog(self) -> GeminiModelCatalog:
        return self._catalog

    def probe(self, credential: str) -> ProviderProbeResult:
        try:
            self._transport.list_models_page(credential)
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
            lambda page_token: self._transport.list_models_page(credential, page_token=page_token)[0],
            force_refresh=force_refresh,
        )

    def _build_request_payload(
        self,
        request: ProviderGenerateRequest,
    ) -> tuple[dict[str, Any], tuple[str, ...]]:
        contents, system_instruction = build_gemini_contents_and_system(request)
        model_info = self._catalog.get_cached_model(request.model_id)
        gen_config, warnings = build_gemini_generation_config(request, model_info=model_info)

        payload: dict[str, Any] = {"contents": contents}
        if system_instruction is not None:
            payload["systemInstruction"] = system_instruction
        if gen_config:
            payload["generationConfig"] = gen_config
        return payload, warnings

    def generate(
        self,
        request: ProviderGenerateRequest,
        credential: str,
        cancellation: ProviderCancellationToken,
    ) -> ProviderGenerateResponse:
        if cancellation.is_cancelled():
            raise ProviderError("provider-stream-interrupted", "Request cancelled.", retryable=False)

        start = time.perf_counter()
        payload, warnings = self._build_request_payload(request)
        data, req_id = self._transport.generate_content(request.model_id, credential, payload)

        safety = normalize_gemini_content_safety(data, provider_request_id=req_id)
        if safety.outcome in ("content-blocked", "content-filtered"):
            raise ProviderError(
                "provider-content-blocked",
                safety.message or "Google Gemini blocked the response.",
                retryable=False,
                provider_request_id=req_id,
            )

        text, finish_reason = extract_gemini_text_from_response(data)
        if request.response_format == "json-object" and text:
            try:
                json.loads(text)
            except Exception as exc:
                raise ProviderError(
                    "provider-protocol-error",
                    "Google Gemini returned invalid JSON for json-object response format.",
                    retryable=False,
                    provider_request_id=req_id,
                ) from exc

        usage = normalize_gemini_usage(data.get("usageMetadata"))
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
        payload, warnings = self._build_request_payload(request)
        accumulator = GeminiStreamAccumulator(on_event)

        req_id = self._transport.stream_generate_content(
            request.model_id,
            credential,
            payload,
            cancellation,
            lambda frame, r_id: accumulator.handle_frame(frame, req_id=r_id),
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
