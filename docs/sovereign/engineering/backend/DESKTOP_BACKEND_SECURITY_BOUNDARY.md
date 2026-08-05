# Desktop Backend Security Boundary — Sovereign AI Studio

## Threat Model

Local processes can connect to 127.0.0.1. Loopback binding alone is insufficient.
Bearer auth is mandatory. The renderer must never hold the token.
IPC senders are validated on every call.

## Electron Main Ownership

Only Electron main spawns, monitors, and terminates the backend.
Only Electron main holds the auth token.
Only Electron main makes authenticated requests.

## Renderer Prohibition

The renderer must never:
- Call the backend directly (no fetch, XMLHttpRequest, WebSocket)
- Receive the auth token
- Receive the backend host, port, or PID
- Receive raw backend stderr or stack traces

## Token Generation

`crypto.randomBytes(48).toString('base64url')` per launch.
Memory-only. Cleared on shutdown (best-effort reference removal).

## Token Lifetime

Created: at backend launch.
Used: in authenticated backend requests by main.
Cleared: after stop or restart.
New token: on every restart.

## Token Transport

Passed only through child process environment (`SOVEREIGN_BACKEND_AUTH_TOKEN`).
Never in command arguments, logs, IPC, preload, or renderer.

## Child Environment

Sanitized fresh object. Proxy variables removed. Python interpreter variables removed.
`NODE_OPTIONS` and `ELECTRON_RUN_AS_NODE` removed.

## Loopback Validation

Backend configured with `SOVEREIGN_BACKEND_HOST=127.0.0.1`.
Startup descriptor `host` field validated to be `127.0.0.1`.
Backend's own Host-header enforcement remains active.

## Startup-Descriptor Validation

All fields validated: service name, host, port range, PID match, protocol versions.
Authenticated readiness required before marking ready.

## Authenticated Requests

All backend requests from main use `Authorization: Bearer <token>`.
Token applied internally in `BackendClient`. Never exposed to renderer code path.

## IPC Sender Validation

`isSenderApproved(event.senderFrame)` validates origin on every IPC handler.
Accepts only local file:// and approved dev origin (127.0.0.1:5173).

## Preload Minimization

Exposes only: `getStatus`, `restart`, `onStatusChanged`.
No generic invoke, send, or on exposed.
Payload validation before forwarding to renderer.

## Renderer Data Minimization

Status snapshot contains: status label, version strings, capabilities, safe error, timestamps.
Does NOT contain: token, host, port, PID, command, environment, logs.

## Logging

Structured JSON to stderr. No token, no auth headers, no request bodies.
Startup descriptor goes to stdout. Never mixed with log stream.

## Secret Leakage Tests

`backend-secret-leak.test.ts` scans source for token patterns.
`renderer-backend-boundary.test.ts` scans for direct HTTP access.

## Process Ownership

Child process owned by lifecycle manager instance.
Termination only via managed stop/shutdown.
No user-controlled PID operations.

## Failure Handling

All errors mapped to stable safe codes before reaching renderer.
Stack traces, OS error details, and raw exceptions never forwarded.

## Known Limitations

1. No mutual TLS
2. IPv6 loopback not enabled
3. Token cannot be memory-zeroed in JavaScript
4. Packaged runtime not yet bundled
