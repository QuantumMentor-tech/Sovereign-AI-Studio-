"""
Global concurrency and per-origin rate-limiting controls for Step 55.
"""
from __future__ import annotations

import asyncio
import time
from datetime import datetime, timezone

from sovereign_backend.browser_tools.models import (
    DEFAULT_MAX_PAGES_PER_ORIGIN_PER_DAY,
    MAX_CONCURRENT_GLOBAL_REQUESTS,
    MIN_DELAY_PER_ORIGIN_SECONDS,
)


class RateLimitExceededError(PermissionError):
    """Raised when per-origin daily or per-run request limits are exceeded."""


class OriginRateLimiter:
    def __init__(
        self,
        *,
        max_global_concurrency: int = MAX_CONCURRENT_GLOBAL_REQUESTS,
        min_delay_per_origin: float = MIN_DELAY_PER_ORIGIN_SECONDS,
        max_pages_per_origin_per_day: int = DEFAULT_MAX_PAGES_PER_ORIGIN_PER_DAY,
    ) -> None:
        self._global_sem = asyncio.Semaphore(max_global_concurrency)
        self._min_delay = min_delay_per_origin
        self._max_daily = max_pages_per_origin_per_day
        self._origin_locks: dict[str, asyncio.Lock] = {}
        self._last_request_ts: dict[str, float] = {}
        self._daily_counts: dict[tuple[str, str], int] = {}

    def _today(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    async def acquire(self, origin: str, *, min_delay_override: float | None = None) -> None:
        today = self._today()
        count = self._daily_counts.get((origin, today), 0)
        if count >= self._max_daily:
            raise RateLimitExceededError(
                f"Daily per-origin page limit ({self._max_daily}) reached for '{origin}'."
            )

        lock = self._origin_locks.setdefault(origin, asyncio.Lock())
        await self._global_sem.acquire()
        try:
            await lock.acquire()
        except BaseException:
            self._global_sem.release()
            raise

        delay = max(self._min_delay, min_delay_override or 0.0)
        last = self._last_request_ts.get(origin)
        if last is not None:
            elapsed = time.monotonic() - last
            if elapsed < delay:
                await asyncio.sleep(delay - elapsed)

        self._last_request_ts[origin] = time.monotonic()
        self._daily_counts[(origin, today)] = count + 1

    def release(self, origin: str) -> None:
        lock = self._origin_locks.get(origin)
        if lock is not None and lock.locked():
            lock.release()
        self._global_sem.release()
