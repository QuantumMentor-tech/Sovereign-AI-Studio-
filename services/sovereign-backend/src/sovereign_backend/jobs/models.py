"""
Job data models — Step 23 (updated from Step 22).
Added: cancelling, cancelled states; ACTIVE_STATES; latest_progress field.
"""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import Any, Literal

JobState = Literal["queued", "running", "cancelling", "cancelled", "succeeded", "failed", "timed-out"]
TERMINAL_STATES: frozenset[str] = frozenset({"succeeded", "failed", "timed-out", "cancelled"})
ACTIVE_STATES: frozenset[str] = frozenset({"queued", "running", "cancelling"})
CANCELLABLE_STATES: frozenset[str] = frozenset({"queued", "running"})


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_job_id() -> str:
    return str(uuid.uuid4())


class JobRecord:
    """Internal mutable job record. Not serialized directly."""

    def __init__(
        self,
        job_id: str,
        client_request_id: str,
        task_type: str,
        task_version: str,
        parameters: dict[str, Any],
        timeout_seconds: int,
    ) -> None:
        self.job_id = job_id
        self.client_request_id = client_request_id
        self.task_type = task_type
        self.task_version = task_version
        self.parameters = parameters
        self.timeout_seconds = timeout_seconds
        self.state: JobState = "queued"
        self.revision: int = 1
        self.created_at: str = _now_iso()
        self.queued_at: str = _now_iso()
        self.started_at: str | None = None
        self.completed_at: str | None = None
        self.result: dict[str, Any] | None = None
        self.error: dict[str, str] | None = None
        self.latest_progress: dict[str, Any] | None = None

    def _bump_revision(self) -> None:
        self.revision += 1

    def transition_running(self) -> None:
        assert self.state == "queued", f"Cannot run from {self.state}"
        self.state = "running"
        self.started_at = _now_iso()
        self._bump_revision()

    def transition_cancelling(self) -> None:
        assert self.state in CANCELLABLE_STATES, f"Cannot cancel from {self.state}"
        self.state = "cancelling"
        self._bump_revision()

    def transition_cancelled(self, cancelled_from: str = "running") -> None:
        assert self.state in ("cancelling", "running", "queued"), f"Cannot complete cancel from {self.state}"
        self.state = "cancelled"
        self.completed_at = _now_iso()
        self._bump_revision()

    def transition_succeeded(self, result: dict[str, Any]) -> None:
        assert self.state == "running", f"Cannot succeed from {self.state}"
        self.state = "succeeded"
        self.result = result
        self.completed_at = _now_iso()
        self._bump_revision()

    def transition_failed(self, code: str, message: str) -> None:
        assert self.state not in TERMINAL_STATES, f"Already terminal: {self.state}"
        self.state = "failed"
        self.error = {"code": code, "message": message}
        self.completed_at = _now_iso()
        self._bump_revision()

    def transition_timed_out(self) -> None:
        assert self.state == "running", f"Cannot time out from {self.state}"
        from sovereign_backend.jobs.errors import ERR_JOB_TIMED_OUT, get_job_safe_message
        self.state = "timed-out"
        self.error = {"code": ERR_JOB_TIMED_OUT, "message": get_job_safe_message(ERR_JOB_TIMED_OUT)}
        self.completed_at = _now_iso()
        self._bump_revision()

    def update_progress(self, progress: dict[str, Any]) -> None:
        """Update latest_progress without bumping revision."""
        self.latest_progress = progress

    @property
    def is_terminal(self) -> bool:
        return self.state in TERMINAL_STATES

    def to_public(self) -> dict[str, Any]:
        """Sanitized public snapshot — no parameters, no client_request_id."""
        snap: dict[str, Any] = {
            "job_id": self.job_id,
            "task_type": self.task_type,
            "task_version": self.task_version,
            "state": self.state,
            "revision": self.revision,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "result": self.result,
            "error": self.error,
        }
        if self.latest_progress is not None:
            snap["progress"] = self.latest_progress
        return snap
