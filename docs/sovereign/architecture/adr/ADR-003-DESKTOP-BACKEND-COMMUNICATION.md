# ADR-003: Desktop-Backend Communication

**Status:** Accepted for architecture blueprint
**Date:** 2026-08-03

## Context

The Electron renderer must communicate with the Python backend to submit tasks and receive
streaming results. The backend session authentication token must never reach the renderer.
The protocol must support streaming tokens, cancellation, progress events, and request
correlation.

## Decision

Use an **authenticated loopback HTTP connection** managed by **Electron main**. The renderer
communicates with the backend only via the typed preload bridge — never directly.

Architecture:
```
Renderer → Preload Bridge → Electron Main → Authenticated Backend Client → Python Backend
```

The session token is held exclusively by Electron main and attached to every outbound request
before it reaches the backend. The renderer never sees the token.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Direct renderer-to-backend HTTP | Renderer would need session token — security violation |
| WebSocket from renderer to backend | Same problem: token exposure to renderer |
| IPC-only (no HTTP, all Electron IPC) | Streaming and binary data poorly suited to Electron IPC; would reimplement HTTP |
| gRPC | Excellent for typed streaming but adds protobuf tooling; HTTP/JSON simpler for local-only use |
| Unix domain socket | Good isolation but cross-platform socket paths are complex |

## Benefits

- Session token never reaches renderer process
- Electron main controls backend lifecycle and session
- Standard HTTP makes backend independently testable
- Streaming via SSE (Server-Sent Events) well-supported in Python async
- Cancellation via DELETE /jobs/{id} or a cancel endpoint
- Request correlation via request ID header

## Risks

- Additional latency hop (renderer → main → backend vs. renderer → backend direct)
- Electron main becomes a message proxy — must be kept lightweight

## Communication Flow

```
Renderer:        sendMessage(request)
Preload:         bridge.sendMessage(request) → IPC to main
Electron Main:   add session token → POST /api/v1/chat → backend
Backend:         process → SSE stream
Electron Main:   forward SSE events → IPC to renderer
Renderer:        receive and display tokens
```

## Cancellation Contract

```
Renderer:        cancelJob(jobId) → IPC to main
Electron Main:   POST /api/v1/jobs/{jobId}/cancel (with session token)
Backend:         signal cancellation token → stop worker → return cancelled status
Electron Main:   forward cancelled event → IPC to renderer
```

## Security Implications

Session token never in renderer = no XSS risk of token exfiltration.
Electron main is the only process that knows the session token.
Backend cannot be accessed by any other local process without the token.

## Validation Plan

- Phase 4: Verify token is not accessible from renderer devtools
- Phase 4: Verify backend rejects all requests without valid token
- Phase 5: Verify streaming delivers tokens with correct backpressure
- Phase 5: Verify cancellation stops generation and leaves no corrupted state

## Revisit Conditions

- Electron IPC overhead becomes a measurable bottleneck for token streaming
- WebSocket becomes necessary for a specific feature (would require security re-evaluation)
