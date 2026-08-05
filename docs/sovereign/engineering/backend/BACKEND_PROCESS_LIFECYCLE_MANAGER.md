# Backend Process Lifecycle Manager — Sovereign AI Studio

## Purpose

Single canonical backend process supervisor for Sovereign AI Studio. Hardened in Phase 4 Step 21.

## Architecture Diagram

```
┌──────────────────────────────────────────────┐
│ Electron Main                                │
│                                              │
│  BackendLifecycleManager (one instance)      │
│  ├── BackendGeneration (monotonic launches)  │
│  ├── BackendOperationGate (serialization)    │
│  ├── BackendRestartBudget (limit: 1 auto)    │
│  ├── BackendHealthScheduler (gen-tagged)     │
│  ├── BackendPowerEvents (suspend/resume)     │
│  ├── BackendLifecycleHistory (bounded, main) │
│  ├── BackendStatusStore (revision-tagged)    │
│  └── BackendOwnedProcess (per-launch)        │
│                                              │
│  ↓ Sanitized status (revision-tagged)        │
│  ↓ via backend:status-changed IPC            │
└──────────────────────────────────────────────┘
        ↓ typed preload bridge
┌──────────────────────────────────────────────┐
│ Renderer (revision-aware context)            │
│ Ignores stale revisions                      │
└──────────────────────────────────────────────┘
```

## Canonical Manager

One `BackendLifecycleManager` instance per Electron process. Never create a second.

## Ownership Boundary

Electron main owns: token, process, host, port, PID, client, health scheduler, lifecycle history.
Renderer receives: sanitized status snapshot with monotonic revision. Nothing else.

## Lifecycle States

idle → starting → ready ⇄ degraded → failed → (restart) → restarting  
      ↓           ↓                     ↓  
   unavailable   stopping →  stopped   unavailable

## Lifecycle Invariants

- At most one owned child exists at any time.
- At most one token is active per generation.
- Health timer belongs to exactly one generation.
- Stale generation callbacks are ignored.
- Final quit prevents future start/restart.
- Status revisions are monotonically increasing.
- No lifecycle history record contains secrets.

## Operation Serialization

`BackendOperationGate` serializes start, stop, restart, quit.
Priority: quit > stop > restart > start > health-check.
Start is idempotent. Stop is idempotent. Restart is serialized.

## Process Generations

Every `BackendLifecycleManager.start()` call increments the internal generation counter.
Every async callback captures its generation and is ignored if generation has advanced.
This prevents stale startup descriptors, exit events, health results, and timeouts from affecting the current process.

## Startup

1. Resolve command (uv development mode)
2. Increment generation
3. Generate fresh token
4. Sanitize child environment
5. Spawn with `shell: false`, `windowsHide: true`
6. Parse versioned startup descriptor
7. Authenticate readiness via `GET /api/v1/health/ready`
8. Retrieve metadata via `GET /api/v1/meta/runtime`
9. Start generation-tagged health scheduler
10. Emit ready status

## Startup Cancellation

Stop during startup: generation is invalidated, child is killed, startup promise resolves to failed state.
Quit during startup: same path, but final quit flag prevents future restarts.

## Ready Verification

Both readiness and metadata must succeed before ready state is entered. Descriptor alone is insufficient.

## Health Monitoring

`BackendHealthScheduler` schedules checks every 10 seconds. No overlapping checks. Tagged with current generation. First failure → degraded. Three failures → failed.

## Degraded State

Service remains running. Health checks continue. Successful check returns to ready.

## Unexpected Exit

Detected via child exit event. Verified against current generation. One automatic restart if budget available.

## Automatic Restart

Budget: 1 per application session. 500ms delay. Fresh token and generation.

## Manual Restart

Cooldown: 5 seconds. Serialized. Fresh token and generation. No budget limit.

## Suspend and Resume

Suspend: health scheduler paused. Child continues running.
Resume: immediate authenticated revalidation. Generation-safe.

## Window Recreation

Same manager instance reused. Start is idempotent in ready state. No duplicate child.

## Development Signals

SIGTERM/SIGINT handled via same guarded shutdown path as normal quit.

## Application Quit

1. `markQuitting()` — prevents future start/restart
2. Stop health scheduler
3. `stop()` via operation gate
4. Electron re-issues quit after backend stops

## Resource Disposal

`dispose()` clears: power event listeners, health scheduler, restart delay timer, generation.

## Diagnostics

`BackendLifecycleHistory` — bounded ring buffer (50 entries), main-only, never exposed to renderer. Contains: event name, state, revision, relative time, safe error code.

## Testing

Unit tests with injected fakes. Real-process integration tests (`RUN_BACKEND_INTEGRATION=true`).

## Known Limitations

1. Backend launch requires uv in PATH
2. No packaged Python runtime
3. Automatic restart limited to 1 per session
4. History not user-visible
5. History not persistent
6. No system-wide orphan scanner

## Step 22 Boundary

Step 22 adds local job and task execution on top of this lifecycle foundation.
