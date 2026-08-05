# Backend Lifecycle Test Baseline — Sovereign AI Studio

## Unit Tests

- `backend-lifecycle-transitions.test.ts` — approved/rejected transitions
- `backend-lifecycle-invariants.test.ts` — invariant validation
- `backend-generation.test.ts` — monotonic generation, stale callback guard
- `backend-operation-gate.test.ts` — serialization, idempotency, quit priority
- `backend-restart-budget.test.ts` — budget limits, manual vs automatic
- `backend-health-scheduler.test.ts` — interval, overlap, pause/resume, disposal
- `backend-power-events.test.ts` — suspend/resume, listener cleanup
- `backend-lifecycle-history.test.ts` — ring buffer, bounded size, no secrets

## Stale-Event Tests

`backend-stale-events.test.ts` — generation guards for startup, exit, health, timeout callbacks

## Race Tests

`backend-lifecycle-races.test.ts` — start+start, start+stop, restart+quit, restart+restart

## Restart-Budget Tests

`backend-restart-budget.test.ts` — automatic limit, manual freedom, no-loop guarantee

## Cleanup Tests

- `backend-listener-cleanup.test.ts` — power events, status store, idempotent dispose
- `backend-timer-cleanup.test.ts` — interval/timeout cleanup after stop

## Window-Recreation Tests

`backend-window-recreation.test.ts` — single manager, no duplicate child, status reattachment

## Signal Tests

`backend-development-signals.test.ts` — markQuitting, final state, double dispose

## Stress Tests

`backend-lifecycle-stress.test.ts` — repeated start/stop idempotency, monotonic revisions, bounded history

## Real-Process Tests

`backend-process-integration.test.ts` — requires `RUN_BACKEND_INTEGRATION=true`

## Completion Contract

`step-21-completion-contract.test.ts` — all modules exist, revision field, no second manager, no new IPC

## Commands

```bash
# All desktop tests
pnpm test:desktop

# Lifecycle-specific
pnpm test:desktop:backend-lifecycle

# Real-process integration
RUN_BACKEND_INTEGRATION=true pnpm test:desktop:backend-integration

# Stress test
RUN_BACKEND_INTEGRATION=true pnpm stress:desktop:backend-lifecycle
```

## Platform Coverage

Verified: win32-x64. macOS and Linux require additional runs.

## Known Limitations

1. Real-process integration tests require uv in PATH
2. Power-event timing tests require real suspend/resume
3. Signal tests use the manager's markQuitting() path (actual OS signals are tested manually)
