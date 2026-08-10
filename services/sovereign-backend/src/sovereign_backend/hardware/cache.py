"""
Hardware snapshot cache — Step 31.
Memory-only. Never persisted. 60-second TTL. Thread-safe.
No hardware fingerprint in cached data.
"""
from __future__ import annotations
import asyncio
import logging
import time
import threading
from typing import Optional

from sovereign_backend.hardware.models import HardwareSnapshot

__all__ = ["HardwareCache"]

logger = logging.getLogger(__name__)

_CACHE_TTL_SECONDS = 60.0


class HardwareCache:
    """
    In-memory hardware snapshot cache.
    One snapshot. 60-second TTL. Thread-safe.
    Stale snapshots returned with warning on refresh failure.
    """

    def __init__(self, ttl_seconds: float = _CACHE_TTL_SECONDS) -> None:
        self._ttl = ttl_seconds
        self._snapshot: Optional[HardwareSnapshot] = None
        self._cached_at: float = 0.0
        self._lock = threading.Lock()
        self._refresh_event: Optional[asyncio.Event] = None
        self._refreshing = False

    def get(self) -> Optional[HardwareSnapshot]:
        """Return cached snapshot if still valid."""
        with self._lock:
            if self._snapshot and self._is_valid():
                return self._snapshot
        return None

    def get_or_stale(self) -> tuple[Optional[HardwareSnapshot], bool]:
        """Return (snapshot, is_stale). Returns stale snapshot with is_stale=True if expired."""
        with self._lock:
            if self._snapshot is None:
                return None, False
            return self._snapshot, not self._is_valid()

    def set(self, snapshot: HardwareSnapshot) -> None:
        with self._lock:
            self._snapshot = snapshot
            self._cached_at = time.monotonic()

    def invalidate(self) -> None:
        with self._lock:
            self._cached_at = 0.0

    def _is_valid(self) -> bool:
        return (time.monotonic() - self._cached_at) < self._ttl

    @property
    def age_seconds(self) -> float:
        with self._lock:
            if self._cached_at == 0.0:
                return float("inf")
            return time.monotonic() - self._cached_at

    def clear(self) -> None:
        """Clear on backend shutdown. No data survives restart."""
        with self._lock:
            self._snapshot = None
            self._cached_at = 0.0
