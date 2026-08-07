"""
Job progress reporting — Step 23.
Monotonic sequence. Bounded messages. No secrets.
"""
from __future__ import annotations
from typing import Any, Callable

__all__ = ["ProgressReporter"]


class ProgressReporter:
    """Reports progress for one job. Monotonic sequence counter."""

    def __init__(
        self,
        job_id: str,
        on_progress: Callable[[dict[str, Any]], None],
    ) -> None:
        self._job_id = job_id
        self._on_progress = on_progress
        self._sequence = 0

    def report(
        self,
        stage: str,
        message: str,
        completed: int | None = None,
        total: int | None = None,
        percentage: float | None = None,
    ) -> None:
        """Emit a progress event. Validates inputs. Truncates long messages."""
        self._sequence += 1
        # Clamp message length
        safe_message = message[:256] if message else ""
        safe_stage = stage[:64] if stage else ""

        # Derive percentage if not supplied
        if percentage is None and completed is not None and total is not None and total > 0:
            percentage = round(completed / total * 100.0, 1)
        if percentage is not None:
            percentage = max(0.0, min(100.0, percentage))

        payload: dict[str, Any] = {
            "sequence": self._sequence,
            "stage": safe_stage,
            "message": safe_message,
        }
        if completed is not None:
            payload["completed_units"] = completed
        if total is not None:
            payload["total_units"] = total
        if percentage is not None:
            payload["percentage"] = percentage

        try:
            self._on_progress(payload)
        except Exception:
            pass  # Progress failures must never break the handler
