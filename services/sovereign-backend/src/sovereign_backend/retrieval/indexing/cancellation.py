"""
Index cancellation exception and cleanup helpers for Step 62.
"""
from __future__ import annotations


class IndexCancelledError(RuntimeError):
    """Raised when an index job is cancelled mid-flight."""
