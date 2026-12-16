"""
RAG cancellation helpers for Step 63.
"""
from __future__ import annotations


class RagCancelledError(RuntimeError):
    """Raised when a RAG run is cancelled mid-flight."""
