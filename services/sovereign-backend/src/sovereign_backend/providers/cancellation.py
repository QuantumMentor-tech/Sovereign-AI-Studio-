"""
Cooperative cancellation token for external provider requests — Step 38.
"""
from __future__ import annotations
import threading

__all__ = ["ProviderCancellationToken"]


class ProviderCancellationToken:
    def __init__(self) -> None:
        self._event = threading.Event()

    def cancel(self) -> None:
        self._event.set()

    def is_cancelled(self) -> bool:
        return self._event.is_set()
