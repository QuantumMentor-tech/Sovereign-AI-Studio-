"""
Cooperative cancellation registry for Step 70 evaluation runs.
"""
from __future__ import annotations

import threading


class CancellationRegistry:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._cancelled_runs: set[str] = set()

    def request_cancel(self, run_id: str) -> None:
        with self._lock:
            self._cancelled_runs.add(run_id)

    def is_cancelled(self, run_id: str) -> bool:
        with self._lock:
            return run_id in self._cancelled_runs

    def clear(self, run_id: str) -> None:
        with self._lock:
            self._cancelled_runs.discard(run_id)
