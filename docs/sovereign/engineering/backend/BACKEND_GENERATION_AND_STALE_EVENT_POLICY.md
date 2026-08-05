# Backend Generation and Stale Event Policy — Sovereign AI Studio

## Purpose

Prevents callbacks from previous process launches from affecting the current lifecycle state.

## Generation Ownership

`BackendGeneration` maintains a monotonic counter. Each `_doStart()` call calls `generation.next()` to get a new generation number. `generation.invalidate()` is called during restart or stop to make all pending callbacks stale.

## Generation Creation

- Initial value: 0
- Each start attempt: `next()` → increments and returns new generation
- Restart: `invalidate()` → makes previous generation stale, then new `start()` → new generation
- Stop: `invalidate()` → makes all pending callbacks stale

## Stale Callback Categories

| Callback | Check |
|---|---|
| Startup descriptor received | `generation.isCurrent(gen)` before processing |
| Child process exit event | `generation.isCurrent(gen)` before handling |
| Health check result | `generation.isCurrent(checkGen)` before updating state |
| Startup timeout | `generation.isCurrent(gen)` before cancelling child |
| Shutdown timeout | `generation.isCurrent(gen)` before escalation |
| Resume revalidation | `generation.isCurrent(gen)` before acting |

## Stale-Event Rejection

When `isCurrent(gen) === false`:
- Event is silently ignored
- No state change
- No renderer status emitted
- No restart triggered
- No restart budget consumed

## Renderer Status Revisions

`BackendStatusStore` maintains a monotonic `revision` counter. Every non-duplicate status transition increments the revision.

Renderer context ignores events with `revision <= currentRevision`. This prevents stale renderer updates from overwriting newer states.

## Security Impact

Stale generation callbacks cannot:
- Consume restart budget for the current process
- Stop the current child
- Emit misleading status to the renderer
- Expose any secret values

## Testing

`backend-generation.test.ts` — unit tests for generation tracking.
`backend-stale-events.test.ts` — stale callback rejection.
`backend-lifecycle-races.test.ts` — concurrent operation stale-event scenarios.
