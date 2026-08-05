# Electron Backend Lifecycle Architecture — Sovereign AI Studio

## Purpose

This document describes the Electron-owned backend lifecycle established in Phase 4 Step 20.
Electron main is the sole owner of the Python backend process.

## Ownership Model

```
Electron Main  ←→  Python Backend (supervised child process)
     ↓
Preload Bridge (narrow typed API)
     ↓
Renderer (sanitized status only — no token, host, port, PID)
```

## Trust Boundary

| Layer | Access | Secret |
|---|---|---|
| Electron Main | Full lifecycle control, token, port, host | Owns all |
| Preload | Typed bridge only | None |
| Renderer | Sanitized status snapshots | None |

## Startup Sequence

```mermaid
sequenceDiagram
  participant Main as Electron Main
  participant Backend as Python Backend
  participant Renderer as Renderer

  Main->>Main: Generate token (crypto.randomBytes)
  Main->>Main: Sanitize child environment
  Main->>Backend: Spawn (shell:false, token via env)
  Backend-->>Main: SOVEREIGN_BACKEND_READY {...} (stdout)
  Main->>Main: Validate descriptor
  Main->>Backend: GET /api/v1/health/ready (Bearer token)
  Backend-->>Main: 200 ready
  Main->>Backend: GET /api/v1/meta/runtime (Bearer token)
  Backend-->>Main: capabilities, version
  Main->>Renderer: status-changed: ready
```

## Token Generation

- `crypto.randomBytes(48).toString('base64url')` = 64-character token
- Generated fresh per backend launch
- Stored only in main-process lifecycle manager
- Cleared after shutdown (best-effort reference removal)
- Never passed to renderer, preload, or arguments

## Environment Sanitization

Parent environment is filtered. Only OS/path variables are preserved.
Proxy variables, Python interpreter variables, and `NODE_OPTIONS` are removed.
Backend variables (`SOVEREIGN_BACKEND_AUTH_TOKEN`, `HOST`, `PORT`, etc.) are added.

## Process Spawn

- Executable: `uv` (fixed, not user-controlled)
- Arguments: `run --project services/sovereign-backend python -m sovereign_backend serve` (fixed)
- `shell: false`
- `windowsHide: true`
- stdin: ignore, stdout: pipe, stderr: pipe

## Startup Descriptor

One line on stdout: `SOVEREIGN_BACKEND_READY {...JSON...}`
All log events on stderr.

## Protocol Validation

Startup descriptor must match: service, host=127.0.0.1, port 1-65535, PID=child PID, protocol versions 1.0.

## Authenticated Verification

After descriptor: `GET /api/v1/health/ready` (authenticated).
Then: `GET /api/v1/meta/runtime` (authenticated).
Backend marked ready only after both succeed.

## Health Monitoring

Interval: 10 seconds. First failure → degraded. Three failures → failed.
Recovery: successful check from degraded → ready.
Health monitoring stops before restart or shutdown.
Timer uses `unref()` to avoid keeping Electron alive.

## Status State Machine

idle → starting → ready → degraded → restarting
      ↓           ↓          ↓
   unavailable  failed     failed
                              ↓
                            stopped

## Automatic Recovery

Maximum 1 automatic restart per session. 500ms delay. New token generated.
Second failure → failed (user restart required).

## User Restart

Triggered by renderer via `backend:restart` IPC. Cooldown: 5 seconds.
Serialized — no concurrent restarts. New token generated.

## Application Shutdown

1. `before-quit` event fires
2. Backend marked quitting (no more restarts)
3. Backend stop requested
4. Wait for process exit (10s timeout)
5. Escalate with SIGKILL if needed
6. Token reference cleared
7. Electron quits

## Packaged-Mode Boundary

Step 20 does not bundle Python or backend.
In packaged mode without uv: status transitions to `unavailable`.

## Testing

Unit tests use dependency injection with fakes (no real process).
Integration tests (`RUN_BACKEND_INTEGRATION=true`) use the real backend.
Secret-leak tests scan source for token exposure.
Renderer-boundary tests scan for direct HTTP access.

## Known Limitations

1. Backend launch depends on uv being in PATH
2. No packaged Python runtime
3. Automatic restart limited to one attempt
4. IPv6 loopback not supported
5. No persistent backend preferences

## Step 21 Boundary

Step 21 will add SQLite, persistent preferences, and workspace data.
The backend process lifecycle established here remains the foundation.
