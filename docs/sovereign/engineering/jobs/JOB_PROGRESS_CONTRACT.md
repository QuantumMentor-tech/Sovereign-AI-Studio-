# Job Progress Contract

**Step 23**

## Overview

Task handlers may optionally receive an `ExecutionContext` (Python backend) which provides `report_progress()`. Progress updates are published as `job.progress` SSE events and applied to the `JobSnapshot.progress` field in the renderer.

## Progress Payload Shape

```json
{
  "sequence": 3,
  "stage": "running-checks",
  "message": "Checking: Authentication active (3/5)",
  "completed_units": 3,
  "total_units": 5,
  "percentage": 60.0
}
```

## Rules

- `sequence` is monotonically increasing per job execution
- `stage` is max 64 chars; `message` is max 256 chars
- `percentage` is clamped to [0.0, 100.0]
- If `completed_units` and `total_units` are provided, `percentage` is derived automatically
- Progress failures in the handler must never crash the job — `ProgressReporter` catches all exceptions

## Renderer Rendering

`JobProgress` renders a `<progress>` element when `job.progress` exists:
- With `percentage`: `<progress value={pct} max={100} />`
- Without `percentage`: indeterminate `<progress />`
- Stage and message shown below the bar

## Backward Compatibility

Handlers that don't accept `ctx` continue to work. `JobManager` uses `inspect.signature` to detect if the handler accepts a second `ctx` parameter.
