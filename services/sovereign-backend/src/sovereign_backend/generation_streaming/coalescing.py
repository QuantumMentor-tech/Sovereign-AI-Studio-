"""
Bounded delta coalescer — Step 36.
Targets <= 20 delta events/sec (50ms window) and <= 4 KiB per coalesced delta.
Emits the first token immediately without artificial delay and preserves exact order.
"""
from __future__ import annotations
import time
from typing import Callable, Optional

from sovereign_backend.generation_streaming.events import sanitize_delta_text
from sovereign_backend.generation_streaming.models import COALESCING_LIMITS

__all__ = ["DeltaCoalescer"]


class DeltaCoalescer:
    def __init__(
        self,
        emit_fn: Callable[[str, int], None],
        *,
        max_delay_ms: int = COALESCING_LIMITS["max_coalescing_delay_ms"],
        max_delta_bytes: int = COALESCING_LIMITS["max_delta_bytes"],
    ) -> None:
        self._emit_fn = emit_fn
        self._max_delay_s = max_delay_ms / 1000.0
        self._max_delta_bytes = max_delta_bytes
        self._pending: list[str] = []
        self._pending_bytes = 0
        self._last_emit_mono: Optional[float] = None
        self._emitted_offset = 0

    @property
    def emitted_offset(self) -> int:
        return self._emitted_offset

    def push(self, raw_delta: str, now_mono: Optional[float] = None) -> None:
        clean = sanitize_delta_text(raw_delta)
        if not clean:
            return
        now = now_mono if now_mono is not None else time.monotonic()

        # First token is emitted immediately without delay
        if self._last_emit_mono is None and not self._pending:
            self._emit_chunk(clean, now)
            return

        clean_bytes = len(clean.encode("utf-8"))
        if self._pending_bytes + clean_bytes > self._max_delta_bytes:
            self.flush(now)
            if clean_bytes > self._max_delta_bytes:
                self._emit_chunk(clean, now)
                return

        self._pending.append(clean)
        self._pending_bytes += clean_bytes

        if self._last_emit_mono is None or (now - self._last_emit_mono) >= self._max_delay_s:
            self.flush(now)

    def flush(self, now_mono: Optional[float] = None) -> None:
        if not self._pending:
            return
        now = now_mono if now_mono is not None else time.monotonic()
        combined = "".join(self._pending)
        self._pending.clear()
        self._pending_bytes = 0
        self._emit_chunk(combined, now)

    def clear(self) -> None:
        self._pending.clear()
        self._pending_bytes = 0

    def _emit_chunk(self, text: str, now_mono: float) -> None:
        if not text:
            return
        offset = self._emitted_offset
        self._emitted_offset += len(text)
        self._last_emit_mono = now_mono
        self._emit_fn(text, offset)
