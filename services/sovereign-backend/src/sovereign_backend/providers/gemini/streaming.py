"""
Gemini streaming SSE extraction and bounds enforcement — Step 41.
"""
from __future__ import annotations
from typing import Any, Callable, Optional

from sovereign_backend.providers.gemini.content_safety import normalize_gemini_content_safety
from sovereign_backend.providers.gemini.models import (
    MAX_ASSEMBLED_RESPONSE_BYTES,
    MAX_NORMALIZED_DELTA_BYTES,
)
from sovereign_backend.providers.gemini.parameter_mapping import normalize_gemini_usage
from sovereign_backend.providers.models import (
    NormalizedUsage,
    ProviderError,
    ProviderStreamEvent,
)

__all__ = ["GeminiStreamAccumulator", "extract_gemini_text_from_response"]


def extract_gemini_text_from_response(data: dict[str, Any]) -> tuple[str, str]:
    candidates = data.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        return "", "STOP"
    first = candidates[0] if isinstance(candidates[0], dict) else {}
    finish_reason = str(first.get("finishReason") or "STOP")
    content = first.get("content")
    parts = content.get("parts") if isinstance(content, dict) else None
    texts: list[str] = []
    if isinstance(parts, list):
        for p in parts:
            if isinstance(p, dict) and not p.get("thought") and isinstance(p.get("text"), str):
                texts.append(p["text"])
    return "".join(texts), finish_reason


class GeminiStreamAccumulator:
    def __init__(self, on_event: Callable[[ProviderStreamEvent], None]) -> None:
        self._on_event = on_event
        self._seq = 1
        self._chunks: list[str] = []
        self._total_bytes = 0
        self.latest_usage = NormalizedUsage(provider_reported=False)
        self.finish_reason = "STOP"
        self._on_event(ProviderStreamEvent(event_type="started", sequence=self._seq))

    def handle_frame(self, frame: dict[str, Any], *, req_id: Optional[str] = None) -> None:
        safety = normalize_gemini_content_safety(frame, provider_request_id=req_id)
        if safety.outcome in ("content-blocked", "content-filtered"):
            raise ProviderError(
                "provider-content-blocked",
                safety.message or "Google Gemini blocked the response.",
                retryable=False,
                provider_request_id=req_id,
            )

        if isinstance(frame.get("usageMetadata"), dict):
            self.latest_usage = normalize_gemini_usage(frame["usageMetadata"])

        candidates = frame.get("candidates")
        if isinstance(candidates, list) and candidates and isinstance(candidates[0], dict):
            cand = candidates[0]
            if cand.get("finishReason"):
                self.finish_reason = str(cand["finishReason"])
            text_chunk, _ = extract_gemini_text_from_response(frame)
            if text_chunk:
                encoded_len = len(text_chunk.encode("utf-8"))
                if encoded_len > MAX_NORMALIZED_DELTA_BYTES:
                    raise ProviderError(
                        "provider-response-too-large",
                        "Google Gemini delta exceeded 16 KiB limit.",
                        retryable=False,
                        provider_request_id=req_id,
                    )
                self._total_bytes += encoded_len
                if self._total_bytes > MAX_ASSEMBLED_RESPONSE_BYTES:
                    raise ProviderError(
                        "provider-response-too-large",
                        "Assembled Google Gemini response exceeded 1 MiB limit.",
                        retryable=False,
                        provider_request_id=req_id,
                    )
                self._chunks.append(text_chunk)
                self._seq += 1
                self._on_event(
                    ProviderStreamEvent(
                        event_type="delta",
                        sequence=self._seq,
                        text_delta=text_chunk,
                    )
                )

    def finalize(self) -> str:
        if self.latest_usage.provider_reported:
            self._seq += 1
            self._on_event(
                ProviderStreamEvent(
                    event_type="usage",
                    sequence=self._seq,
                    usage=self.latest_usage,
                )
            )
        self._seq += 1
        self._on_event(
            ProviderStreamEvent(
                event_type="completed",
                sequence=self._seq,
                finish_reason=self.finish_reason,
                usage=self.latest_usage,
            )
        )
        return "".join(self._chunks)
