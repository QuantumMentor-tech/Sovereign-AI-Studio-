"""Tests for job progress — Step 23."""
import asyncio
import pytest
from sovereign_backend.jobs.progress import ProgressReporter


def test_progress_sequence_monotonic():
    reports = []
    reporter = ProgressReporter("job-1", lambda p: reports.append(p))
    reporter.report("stage1", "msg1", percentage=10.0)
    reporter.report("stage2", "msg2", percentage=50.0)
    assert reports[0]["sequence"] == 1
    assert reports[1]["sequence"] == 2


def test_progress_message_truncated():
    reports = []
    reporter = ProgressReporter("job-1", lambda p: reports.append(p))
    reporter.report("stage", "x" * 300)
    assert len(reports[0]["message"]) <= 256


def test_progress_percentage_derived():
    reports = []
    reporter = ProgressReporter("job-1", lambda p: reports.append(p))
    reporter.report("stage", "msg", completed=2, total=4)
    assert reports[0].get("percentage") == 50.0


def test_progress_failure_does_not_raise():
    """Progress callback failures must not break the caller."""
    def bad_callback(p):
        raise RuntimeError("callback failed")
    reporter = ProgressReporter("job-1", bad_callback)
    reporter.report("stage", "msg")  # Should not raise


@pytest.mark.asyncio
async def test_production_task_reports_progress():
    """diagnostics.backend-self-check should report progress."""
    from sovereign_backend.tasks.diagnostics import backend_self_check
    from sovereign_backend.jobs.cancellation import CancellationHandle
    from sovereign_backend.jobs.execution_context import ExecutionContext
    from sovereign_backend.jobs.progress import ProgressReporter

    progress_events = []
    cancel = CancellationHandle()
    reporter = ProgressReporter("job-1", lambda p: progress_events.append(p))
    ctx = ExecutionContext("job-1", "1.0", cancel, reporter)
    result = await backend_self_check({}, ctx)
    assert result["status"] == "passed"
    assert len(progress_events) >= 5
    # Verify 100% at end
    assert progress_events[-1]["percentage"] == 100.0
