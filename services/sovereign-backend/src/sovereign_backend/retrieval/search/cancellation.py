"""
Search cancellation helpers for Step 62.
"""
from __future__ import annotations


class SearchCancelledError(RuntimeError):
    """Raised when a search request is cancelled or exceeds timeout."""
