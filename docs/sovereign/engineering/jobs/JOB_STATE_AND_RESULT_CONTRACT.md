# Job State and Result Contract

## Job Identifier

UUID v4 — `str(uuid.uuid4())`. Backend-generated. Opaque to renderer. Not a filesystem path.

## Client Request Identifier

UUID v4 — generated in Electron main. Not user-supplied. Used for in-memory idempotency only.

## States

| State | Meaning |
|---|---|
| queued | Accepted and waiting for a worker |
| running | Worker has started execution |
| succeeded | Handler completed and result validated |
| failed | Error during execution or startup |
| timed-out | Handler exceeded timeout |

## Transitions

| From | To | Reason |
|---|---|---|
| queued | running | Worker picks up |
| queued | failed | Shutdown or internal error |
| running | succeeded | Handler success + result validated |
| running | failed | Handler exception or result invalid |
| running | timed-out | asyncio.wait_for timeout |

Terminal states (no further transitions): succeeded, failed, timed-out

## Revisions

Integer starting at 1. Increments on every state change. Terminal revision never changes. Renderer ignores older revisions.

## Timestamps

ISO 8601 UTC. `created_at`, `queued_at`, `started_at`, `completed_at`.

## Results

Dict with string keys. Max 256 KiB JSON. Null for non-succeeded jobs.

## Errors

`{"code": "...", "message": "..."}`. Safe codes only. No traceback. No Python class name.

## Terminal States

Jobs in terminal states are never re-executed. No automatic retry.

## Idempotency

Same `client_request_id` + same `task_type` + same `task_version` → return existing job.
Same `client_request_id` + different payload → 409 idempotency_conflict.
Cleared when job is evicted from history.

## Retention

200 records. Oldest terminal evicted first. Active jobs never evicted.

## Restart Behavior

Backend restart clears all in-memory job records. Renderer must not assume old job IDs are valid after restart.

## Persistence Boundary

Step 22: memory-only. No SQLite. No disk. No inter-process sharing.
