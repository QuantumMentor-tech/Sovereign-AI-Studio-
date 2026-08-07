# Job Cancellation Contract

**Step 23**

## Overview

Jobs in `queued` or `running` state can be cancelled. The cancellation is cooperative — handlers check `ctx.is_cancellation_requested()` or call `ctx.checkpoint()` at safe points.

## State Machine

```
queued ──cancel──► cancelled (direct, if not yet running)
running ──cancel──► cancelling ──grace period──► cancelled
cancelling ──(handler exits)──► cancelled
```

Terminal states (`succeeded`, `failed`, `timed-out`, `cancelled`) cannot be cancelled.

## API

**Renderer:** `window.sovereign.jobs.cancel(jobId)` → `Promise<JobSnapshot>`

**Backend REST:** `POST /api/v1/jobs/{job_id}/cancel`  
- 200: returns updated snapshot  
- 404: job not found  
- 409: job already in terminal state  
- 503: service shutting down  

## Cancellable States

```typescript
// Desktop
export const CANCELLABLE_JOB_STATES = new Set<JobState>(['queued', 'running', 'cancelling']);
```

```python
# Backend
CANCELLABLE_STATES: frozenset[str] = frozenset({"queued", "running"})
```

Note: the renderer includes `cancelling` in the cancellable set (to allow the cancel button to remain visible while cancelling). The backend only transitions from `queued` or `running` to `cancelling`.

## Grace Period

After a handler task is cancelled, `CancellationHandle.wait_grace_then_cancel()` waits **5 seconds** for cooperative cleanup before force-cancelling the asyncio task.

## Idempotency

Calling `cancel_job()` on a terminal job returns the current snapshot without error. Calling it on a `cancelling` job raises `ERR_CANCELLATION_INVALID_STATE` (409).

## UI

`JobCancelControl` renders a Cancel button for cancellable jobs. While `state === 'cancelling'`, the button shows "Cancelling…" and is disabled. For terminal states the component returns `null`.
