# Backend Suspend and Resume Policy — Sovereign AI Studio

## Purpose

Prevents backend health monitoring from timing out incorrectly during system sleep, and revalidates backend readiness after resume.

## Power-Monitor Ownership

`BackendPowerEvents` registers listeners on Electron `powerMonitor`. Listeners are registered once after manager creation. Disposed during `manager.dispose()`. Supports fake adapter injection for unit tests.

## Suspend Behavior

On `suspend` event:
1. `_handleSuspend()` is called.
2. If state is `ready` or `degraded`, health scheduler is paused.
3. Backend child continues running (not stopped, not restarted).
4. Restart budget is not consumed.
5. Renderer status is not changed unless a real health failure follows.

## Health Timer Pause

`BackendHealthScheduler.pause()` clears the interval timer without marking the scheduler stopped. The scheduler remains runnable for resume.

## Resume Revalidation

On `resume` event:
1. `_handleResume()` is called.
2. If `isFinalQuitRequested` or state is not `ready`/`degraded`, ignored.
3. Generation is checked — stale resume is ignored.
4. `healthScheduler.resume(gen)` triggers an immediate authenticated readiness check via `setTimeout(fn, 0)`.
5. On success: state returns to `ready` if degraded.
6. On failure: normal degraded/failed logic applies.
7. Normal health interval resumes after immediate check.

## Failure Behavior

If the immediate resume check fails:
- Enter degraded state.
- Normal three-failure policy applies in subsequent checks.
- Automatic restart budget applies if process exits unexpectedly.

## Generation Safety

Resume check captures current generation. Stale resume checks (from prior generation) are ignored. Resume cannot create a duplicate process.

## Quit Interaction

If `isFinalQuitRequested` is true when resume fires: resume is ignored entirely.

## Window Interaction

Window lifecycle does not affect power event handling. Manager is alive regardless of window state.

## Platform Limitations

- `powerMonitor` may not fire on all platforms or in all Electron contexts.
- Graceful degradation: if `powerMonitor` is unavailable, health continues on normal interval.
- Cross-platform verified: Windows. macOS and Linux behavior requires additional verification.

## Testing

`backend-power-events.test.ts` — fake adapter tests for suspend/resume.
