"""
Memory-only bounded private event retention buffers — Step 36.
Enforces max 512 delta events, max 1 MiB delta bytes per generation,
and 5-minute post-completion recovery lifetime. Never written to logs or SQLite.
"""
from __future__ import annotations
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Optional

from sovereign_backend.generation_streaming.events import GenerationEventEnvelope
from sovereign_backend.generation_streaming.models import RETENTION_LIMITS

__all__ = ["PrivateGenerationBuffer", "PrivateRetentionStore"]


@dataclass
class PrivateGenerationBuffer:
    generation_run_id: str
    max_events: int = RETENTION_LIMITS["max_retained_deltas_per_generation"]
    max_bytes: int = RETENTION_LIMITS["max_retained_delta_bytes_per_generation"]
    events: deque[tuple[GenerationEventEnvelope, int]] = field(default_factory=deque)
    total_bytes: int = 0
    evicted_any: bool = False
    completed_at_mono: Optional[float] = None

    def append(self, event: GenerationEventEnvelope) -> None:
        size = len(event.model_dump_json().encode("utf-8"))
        self.events.append((event, size))
        self.total_bytes += size
        while len(self.events) > self.max_events or self.total_bytes > self.max_bytes:
            _, dropped_size = self.events.popleft()
            self.total_bytes = max(0, self.total_bytes - dropped_size)
            self.evicted_any = True

    def mark_completed(self) -> None:
        if self.completed_at_mono is None:
            self.completed_at_mono = time.monotonic()

    def is_expired(self, now_mono: Optional[float] = None) -> bool:
        if self.completed_at_mono is None:
            return False
        now = now_mono if now_mono is not None else time.monotonic()
        return (now - self.completed_at_mono) > RETENTION_LIMITS["completed_recovery_lifetime_seconds"]

    def replay_since(self, last_event_id: int) -> tuple[list[GenerationEventEnvelope], bool]:
        """
        Return (events_after_last_id, gap_detected).
        If events were evicted and last_event_id is older than the earliest retained event,
        gap_detected is True so caller should send a snapshot instead.
        """
        if not self.events:
            return [], self.evicted_any
        earliest_id = self.events[0][0].event_id
        if self.evicted_any and last_event_id < earliest_id - 1:
            return [], True
        return [ev for ev, _ in self.events if ev.event_id > last_event_id], False


class PrivateRetentionStore:
    def __init__(self) -> None:
        self._buffers: dict[str, PrivateGenerationBuffer] = {}

    def get_or_create(self, generation_run_id: str) -> PrivateGenerationBuffer:
        self.prune_expired()
        buf = self._buffers.get(generation_run_id)
        if buf is None:
            buf = PrivateGenerationBuffer(generation_run_id=generation_run_id)
            self._buffers[generation_run_id] = buf
        return buf

    def get(self, generation_run_id: str) -> Optional[PrivateGenerationBuffer]:
        self.prune_expired()
        return self._buffers.get(generation_run_id)

    def mark_completed(self, generation_run_id: str) -> None:
        buf = self._buffers.get(generation_run_id)
        if buf is not None:
            buf.mark_completed()

    def clear(self, generation_run_id: str) -> None:
        self._buffers.pop(generation_run_id, None)

    def prune_expired(self) -> None:
        now = time.monotonic()
        expired = [gid for gid, buf in self._buffers.items() if buf.is_expired(now)]
        for gid in expired:
            self._buffers.pop(gid, None)
