# SSE Security and Replay Policy

**Step 23**

## Authentication

The `/api/v1/jobs/events` endpoint requires a Bearer token in the `Authorization` header. There is no unauthenticated access. The token is generated per backend startup and is never included in URLs or query strings.

## Transport

- **Protocol:** HTTP/1.1 (not HTTPS — loopback only, 127.0.0.1)
- **Client:** Node.js `http.request` in Electron main (never browser `EventSource`)
- **Access:** Electron main only. The renderer never connects to the backend directly.

## CORS / External Access

No CORS headers are set on the SSE endpoint. The backend binds to `127.0.0.1` only. External access is structurally impossible.

## Event History

The `EventBroker` retains up to **1,000** events in a bounded `deque`. Events older than this are evicted. If a client requests replay from before the oldest retained event, a `stream.reset` is emitted and the client must reconcile via the job list endpoint.

## Replay Headers

On reconnect, the client sends:
- `Last-Event-ID`: the last successfully processed event ID
- `X-Backend-Session-Id`: the session ID from the last received event

If the session ID has changed (backend restarted), the server immediately sends `stream.reset` and closes the generator.

## Backpressure

Each subscriber has a bounded queue of **256** entries. If the queue fills, the subscriber receives a `None` sentinel (which the SSE layer converts to `stream.reset`) and is removed. The slow subscriber must reconnect.

## Maximum Event Size

Individual SSE events are capped at **64 KiB**. Oversized events are dropped with a warning log. The SSE line parser caps individual lines at **16 KiB** and the overall buffer at **128 KiB**.

## Heartbeats

The SSE generator yields `: heartbeat\n\n` if no event arrives within `HEARTBEAT_INTERVAL_SECONDS` (15s). The client resets its no-data timer (60s) on any data received, including heartbeats.
