"""
MCP sampling, roots, and notification rate-limit policies for Step 57.
"""
from __future__ import annotations

import time
from collections import deque

from sovereign_backend.extensions.models import MAX_NOTIFICATIONS_PER_SEC


class SamplingDisabledError(PermissionError):
    """Raised when an MCP server attempts server-initiated LLM sampling."""


class NotificationFloodError(PermissionError):
    """Raised when an MCP server exceeds the notification rate limit."""


def assert_sampling_disabled() -> None:
    raise SamplingDisabledError("Server-initiated MCP sampling is disabled by default in Step 57.")


class NotificationRateLimiter:
    def __init__(self, max_per_sec: int = MAX_NOTIFICATIONS_PER_SEC) -> None:
        self._max = max_per_sec
        self._windows: dict[str, deque[float]] = {}

    def check_and_record(self, server_id: str) -> None:
        now = time.monotonic()
        dq = self._windows.setdefault(server_id, deque())
        while dq and (now - dq[0]) > 1.0:
            dq.popleft()
        if len(dq) >= self._max:
            raise NotificationFloodError(
                f"MCP server '{server_id}' exceeded {self._max} notifications/sec limit."
            )
        dq.append(now)
