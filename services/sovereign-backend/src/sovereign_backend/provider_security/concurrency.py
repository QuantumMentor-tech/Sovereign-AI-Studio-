"""
External request concurrency limiter (Step 43).
Defaults: max 2 concurrent global, 1 per provider, 20 queued requests.
"""
from __future__ import annotations

from dataclasses import dataclass
import threading


@dataclass(slots=True)
class ConcurrencySnapshot:
    active_global: int
    active_by_provider: dict[str, int]
    queued_requests: int
    max_concurrent_global: int
    max_concurrent_per_provider: int
    max_queued_requests: int


class ExternalRequestConcurrencyLimiter:
    def __init__(
        self,
        *,
        max_concurrent_global: int = 2,
        max_concurrent_per_provider: int = 1,
        max_queued_requests: int = 20,
    ) -> None:
        self._lock = threading.Lock()
        self._max_global = max(1, max_concurrent_global)
        self._max_per_provider = max(1, max_concurrent_per_provider)
        self._max_queued = max(0, max_queued_requests)
        self._active_global = 0
        self._active_by_provider: dict[str, int] = {}
        self._queued = 0

    def try_acquire(self, provider_id: str) -> tuple[bool, str | None]:
        with self._lock:
            if self._active_global >= self._max_global:
                return False, f"Global external request concurrency limit ({self._max_global}) reached."
            current_provider = self._active_by_provider.get(provider_id, 0)
            if current_provider >= self._max_per_provider:
                return False, f"Provider '{provider_id}' concurrency limit ({self._max_per_provider}) reached."
            self._active_global += 1
            self._active_by_provider[provider_id] = current_provider + 1
            return True, None

    def release(self, provider_id: str) -> None:
        with self._lock:
            if self._active_global > 0:
                self._active_global -= 1
            current = self._active_by_provider.get(provider_id, 0)
            if current <= 1:
                self._active_by_provider.pop(provider_id, None)
            else:
                self._active_by_provider[provider_id] = current - 1

    def update_limits(
        self,
        *,
        max_concurrent_global: int,
        max_concurrent_per_provider: int,
        max_queued_requests: int,
    ) -> None:
        with self._lock:
            self._max_global = max(1, min(max_concurrent_global, 16))
            self._max_per_provider = max(1, min(max_concurrent_per_provider, 8))
            self._max_queued = max(0, min(max_queued_requests, 100))

    def snapshot(self) -> ConcurrencySnapshot:
        with self._lock:
            return ConcurrencySnapshot(
                active_global=self._active_global,
                active_by_provider=dict(self._active_by_provider),
                queued_requests=self._queued,
                max_concurrent_global=self._max_global,
                max_concurrent_per_provider=self._max_per_provider,
                max_queued_requests=self._max_queued,
            )
