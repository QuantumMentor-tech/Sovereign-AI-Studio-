"""
Compatible provider SSE streaming parser — Step 42.
"""
from __future__ import annotations
from typing import Any, Callable

from sovereign_backend.providers.models import (
    NormalizedUsage,
    ProviderError,
    ProviderStreamEvent,
)

__all__ = ["CompatibleStreamAccumulator"]

_MAX_ASSEMBLED_BYTES = 1 * 1024 * 1024


class CompatibleStreamAccumulator:
    def __init__(self, on_event: Callable[[ProviderStreamEvent], None]) -> None:
        self._on_event = on_event
        self._seq = 1
        self._chunks: list[str] = []
        self._total_bytes = 0
        self.finish_reason = "stop"
        self.latest_usage = NormalizedUsage(provider_reported=False)
        self._on_event(ProviderStreamEvent(event_type="started", sequence=self._seq))

    def handle_frame(self, frame: dict[str, Any]) -> None:
        usage_d = frame.get("usage")
        if isinstance(usage_d, dict):
            pt = usage_d.get("prompt_tokens")
            ct = usage_d.get("completion_tokens")
            tt = usage_d.get("total_tokens")
            self.latest_usage = NormalizedUsage(
                input_tokens=int(pt) if isinstance(pt, int) else None,
                output_tokens=int(ct) if isinstance(ct, int) else None,
                total_tokens=int(tt) if isinstance(tt, int) else None,
                provider_reported=True,
            )
            self._seq += 1
            self._on_event(ProviderStreamEvent(event_type="usage", sequence=self._seq, usage=self.latest_usage))

        choices = frame.get("choices")
        if isinstance(choices, list) and choices and isinstance(choices[0], dict):
            ch = choices[0]
            if ch.get("finish_reason"):
                self.finish_reason = str(ch["finish_reason"])
            delta = ch.get("delta")
            if isinstance(delta, dict) and isinstance(delta.get("content"), str) and delta["content"]:
                text_delta = delta["content"]
                self._total_bytes += len(text_delta.encode("utf-8"))
                if self._total_bytes > _MAX_ASSEMBLED_BYTES:
                    raise ProviderError("provider-response-too-large", "Assembled compatible stream exceeded 1 MiB.", retryable=False)
                self._chunks.append(text_delta)
                self._seq += 1
                self._on_event(ProviderStreamEvent(event_type="delta", sequence=self._seq, text_delta=text_delta))

    def finalize(self) -> str:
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
