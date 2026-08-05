# Backend Process Startup and Shutdown — Sovereign AI Studio

## Launch Command

```
uv run --project services/sovereign-backend python -m sovereign_backend serve
```

Fixed executable (`uv`). Fixed arguments. `shell: false`. `windowsHide: true`.

## Repository Resolution

`BackendCommandResolver` locates repo root via marker files.
Markers: `services/sovereign-backend/pyproject.toml`, `apps/desktop/package.json`, `docs/sovereign/VISION_MANIFEST.json`.
Returns `unavailable` if markers not found.

## Child Environment

Sanitized via `buildBackendChildEnv`. Fresh object, never mutates `process.env`.
Adds: `SOVEREIGN_BACKEND_AUTH_TOKEN`, `HOST=127.0.0.1`, `PORT=0`, `ENABLE_API_DOCS=false`.

## Spawn Options

- `shell: false`
- `windowsHide: true`
- `detached: false`
- stdin: `ignore`
- stdout: `pipe`
- stderr: `pipe`

## Stdout Protocol

Only the startup descriptor line. Parser handles CRLF and LF.
Max line: 16 KiB. Duplicate descriptor rejected. Timeout: 20 seconds.

## Stderr Policy

Redacted ring buffer (max 100 lines). Never forwarded to renderer.
`redactStderrLine` removes Bearer tokens and AUTH_TOKEN values.

## Startup Timeout

Default: 20 seconds. On timeout: kill child, mark failed.

## Descriptor Validation

All fields validated. Host must be 127.0.0.1. Port 1-65535. PID must match child PID.

## Ready Verification

1. `GET /api/v1/health/ready` (authenticated)
2. `GET /api/v1/meta/runtime` (authenticated)
Both must succeed before `ready` state.

## Health Monitoring

Interval: 10 seconds. Uses `unref()`. Degraded after 1 failure. Failed after 3.

## Unexpected Exit

Detected via child `exit` event. Auto-restart attempted once.

## Automatic Restart Limit

1 per session. 500ms delay. Fresh token.

## Manual Restart

User-triggered via IPC. Cooldown: 5 seconds. Fresh token.

## Shutdown Timeout

Default: 10 seconds. SIGTERM → wait → SIGKILL if needed.

## Termination Escalation

If child does not exit within timeout, SIGKILL is sent.
Token reference is cleared regardless.

## Electron Quit Coordination

`before-quit` event → prevent quit → stop backend → re-issue quit.
`_isHandlingQuit` flag prevents loop.

## Orphan Prevention

`BackendProcessWrapper.stop()` ensures child is terminated before manager exits.
Token and client references cleared after stop.

## Cross-Platform Considerations

- Windows: `windowsHide: true` prevents console window
- POSIX: SIGTERM sent on graceful stop
- All platforms: SIGKILL escalation after timeout
