# Backend Operation Serialization — Sovereign AI Studio

## Purpose

Prevents concurrent lifecycle mutations from creating duplicate children, race conditions, or inconsistent state.

## Operation Types

| Operation | Type |
|---|---|
| start | Exclusive (serialized) |
| stop | Exclusive (serialized) |
| restart | Exclusive (serialized) |
| quit | Exclusive (highest priority) |
| health-check | Non-exclusive (bypasses gate) |
| resume-check | Non-exclusive (bypasses gate) |

## Priority

quit > stop > restart > start > health-check

## Exclusive Operations

Only one exclusive operation runs at a time. `BackendOperationGate.runExclusive()` serializes operations and exposes the active operation name.

## Idempotency

- `start()` in `ready`/`degraded`: returns immediately, no second child.
- `stop()` in `stopped`/`idle`: returns immediately, no error.

## Reentrancy

Reentrant calls to `runExclusive` for the same or different exclusive operations wait for the active operation to complete.

## Start + Stop

If `stop()` is called while `start()` is in progress, the generation is invalidated. The spawned child is killed. Stop waits for child exit.

## Start + Restart

If `restart()` is called while a start is pending: rejected with "operation in progress" if gate is active.

## Restart + Quit

Quit marks `isFinalQuitRequested`. Any pending restart operation is blocked. Quit proceeds through the stop path.

## Health-Check Coordination

Health checks do not block or wait for exclusive operations. They are generation-tagged and ignored when the generation advances (e.g., during restart).

## Error Cleanup

If an exclusive operation throws, the gate is released. Future operations can proceed normally.

## Deadlock Prevention

No circular waits. Health checks never hold the exclusive gate. Stop cannot wait for restart which cannot wait for stop.

## Testing

`backend-operation-gate.test.ts` — direct gate tests.
`backend-lifecycle-races.test.ts` — concurrent operation tests.
