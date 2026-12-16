"""
Cancellation helpers for Step 61 ingestion jobs.
"""
from __future__ import annotations


class IngestionCancelledError(RuntimeError):
    """Raised when an ingestion job is cancelled mid-flight."""
