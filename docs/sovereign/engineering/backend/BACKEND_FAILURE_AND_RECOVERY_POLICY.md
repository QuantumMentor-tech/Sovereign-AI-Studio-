# Backend Failure and Recovery Policy — Sovereign AI Studio

## Failure Categories

1. **Startup failure** — spawn failed, timeout, protocol error, auth error
2. **Health degradation** — readiness check fails temporarily
3. **Unexpected exit** — process exits outside controlled stop
4. **Restart failure** — recovery attempt fails
5. **Shutdown failure** — process does not exit within timeout

## Safe Error Codes

See `backend-errors.ts` for all stable codes (e.g., `backend_executable_unavailable`, `backend_start_timeout`, `backend_health_failed`).

## Startup Failure

Lifecycle manager transitions to `failed`.
`canRetry: true` in status snapshot.
One automatic restart attempted after 500ms delay.

## Authentication Failure

Status transitions to `failed`.
Safe message: "Authentication with the backend service failed."
User restart available.

## Health Degradation

First failure → `degraded` state.
Subsequent success → `ready` state restored.
Three consecutive failures → `failed` state.

## Unexpected Exit

Health monitoring stopped.
Token and client references cleared.
One automatic restart attempted if limit not reached.
Second failure → permanent `failed` until user action.

## Automatic Restart

Limit: 1 per session.
Delay: 500ms.
New token generated.
No exponential backoff in Step 20.

## Restart Limit

After maximum automatic restarts, `canRetry: true` allows user-triggered restart.
User restart may be used as many times as needed.

## User Retry

Triggered via `backend:restart` IPC.
Cooldown: 5 seconds.
Generates new token.
No limit on user restarts.

## Shutdown Failure

Timeout: 10 seconds.
Escalation: SIGKILL after timeout.
Safe error: `backend_shutdown_timeout` logged to main process.

## Renderer Messaging

All error codes are stable public strings.
Safe human-readable messages from `getSafeMessage()`.
No OS error details, stack traces, or raw exceptions in renderer.

## Logging

All lifecycle events logged as structured JSON to stderr.
No token logged. No auth headers logged.

## No Infinite Loops

Automatic restart is strictly limited to 1.
User restarts require explicit action.
Health checks use `unref()` timers.

## Known Limitations

1. Automatic restart limited to 1 per session
2. No exponential backoff
3. No cross-session restart history
