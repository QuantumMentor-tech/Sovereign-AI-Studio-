"""
DeepSeek streaming parser — Step 42.
Separates final-answer content from reasoning_content and discards reasoning deltas immediately.
"""
from __future__ import annotations
from typing import Any, Callable

from sovereign_backend.providers.deepseek.message_mapping import normalize_deepseek_usage
from sovereign_backend.providers.models import (
    NormalizedUsage,
    ProviderError,
    ProviderStreamEvent,
)

__all__ = ["DeepSeekStreamAccumulator"]

_MAX_ASSEMBLED_BYTES = 1 * 1024 * 1024  # 1 MiB


class DeepSeekStreamAccumulator:
    def __init__(self, on_event: Callable[[ProviderStreamEvent], None]) -> None:
        self._on_event = on_event
        self._seq = 1
        self._chunks: list[str] = []
        self._total_bytes = 0
        self.reasoning_used = False
        self.finish_reason = "stop"
        self.latest_usage = NormalizedUsage(provider_reported=False)
        self._on_event(ProviderStreamEvent(event_type="started", sequence=self._seq))

    def handle_frame(self, frame: dict[str, Any]) -> None:
        if isinstance(frame.get("usage"), dict):
            self.latest_usage = normalize_deepseek_usage(
                frame["usage"],
                reasoning_used=self.reasoning_used,
            )

        choices = frame.get("choices")
        if isinstance(choices, list) and choices and isinstance(choices[0], dict):
            ch = choices[0]
            if ch.get("finish_reason"):
                self.finish_reason = str(ch["finish_reason"])
            delta = ch.get("delta")
            if isinstance(delta, dict):
                # Detect reasoning_content and discard immediately — never forward, store, or log
                if isinstance(delta.get("reasoning_content"), str) and delta["reasoning_content"]:
                    self.reasoning_used = True
                content_delta = delta.get("content")
                if isinstance(content_delta, str) and content_delta:
                    self._total_bytes += len(content_delta.encode("utf-8"))
                    if self._total_bytes > _MAX_ASSEMBLED_BYTES:
                        raise ProviderError(
                            "provider-response-too-large",
                            "Assembled DeepSeek stream exceeded 1 MiB limit.",
                            retryable=False,
                        )
                    self._chunks.append(content_delta)
                    self._seq += 1
                    self._on_event(
                        ProviderStreamEvent(
                            event_type="delta",
                            sequence=self._seq,
                            text_delta=content_delta,
                        )
                    )

    def finalize(self) -> str:
        # Ensure reasoning_used flag is reflected in final usage
        final_extra = dict(self.latest_usage.extra)
        final_extra["reasoning_used"] = self.reasoning_used
        self.latest_usage = NormalizedUsage(
            input_tokens=self.latest_usage.input_tokens,
            output_tokens=self.latest_usage.output_tokens,
            cached_input_tokens=self.latest_usage.cached_input_tokens,
            total_tokens=self.latest_usage.total_tokens,
            provider_reported=self.latest_usage.provider_reported,
            extra=final_extra,
        )
        self._seq += 1
        self._on_event(ProviderStreamEvent(event_type="usage", sequence=self._seq, usage=self.latest_usage))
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
