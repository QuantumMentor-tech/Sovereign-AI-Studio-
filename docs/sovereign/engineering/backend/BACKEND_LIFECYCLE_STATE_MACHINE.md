# Backend Lifecycle State Machine — Sovereign AI Studio

## State Inventory

| State | Meaning |
|---|---|
| `idle` | Manager exists, no startup attempted |
| `starting` | Child spawned, startup descriptor pending |
| `ready` | Authenticated, metadata retrieved, health monitoring active |
| `degraded` | Running but first health check failed |
| `restarting` | Controlled stop-and-start in progress |
| `stopping` | Shutdown in progress |
| `stopped` | Clean expected stop |
| `failed` | Startup, health, or unexpected exit failure |
| `unavailable` | Backend command not available (packaged mode) |

## Transition Table

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> starting : start_requested
    idle --> unavailable : command_unavailable
    idle --> stopping : stop_requested
    starting --> ready : start_succeeded
    starting --> failed : start_failed
    starting --> stopping : stop_during_startup
    starting --> unavailable : command_unavailable
    ready --> degraded : health_degraded
    ready --> restarting : restart_requested
    ready --> stopping : stop_requested
    ready --> failed : health_failed_terminal
    degraded --> ready : health_recovered
    degraded --> restarting : restart_requested
    degraded --> stopping : stop_requested
    degraded --> failed : health_failed_terminal
    restarting --> ready : restart_succeeded
    restarting --> failed : restart_failed
    restarting --> stopping : stop_requested
    restarting --> unavailable : command_unavailable
    failed --> starting : retry_requested
    failed --> restarting : restart_requested
    failed --> stopping : stop_requested
    failed --> unavailable : command_unavailable
    unavailable --> starting : retry_requested
    unavailable --> stopping : stop_requested
    stopping --> stopped : stop_succeeded
    stopping --> failed : stop_failed
    stopped --> starting : start_requested
    stopped --> unavailable : command_unavailable
```

## Invalid Transitions (examples)

- `idle` → `ready` — forbidden
- `stopped` → `degraded` — forbidden
- `unavailable` → `ready` — forbidden
- `stopping` → `restarting` — forbidden

## Idempotent Operations

- `start()` in `ready`: returns current status, no spawn
- `stop()` in `stopped`/`idle`: returns immediately, no error

## Quit Priority

Application quit supersedes all other operations. `markQuitting()` sets the final-quit flag. The operation gate blocks new start/restart after final quit.

## Renderer Status Mapping

Internal states → renderer `BackendRendererStatus`:

| Internal | Renderer |
|---|---|
| idle | starting |
| starting | starting |
| ready | ready |
| degraded | degraded |
| restarting | restarting |
| stopping | stopping |
| stopped | stopped |
| failed | failed |
| unavailable | unavailable |
