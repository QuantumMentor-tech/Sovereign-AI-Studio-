# Generation Reconnect and Recovery

**Phase 6, Step 36**

- Electron main reconnects to `GET /api/v1/generations/events` using `Last-Event-ID` and `X-Backend-Session-ID`.
- Retained events are replayed when available; evicted gaps trigger `generation.snapshot`.
- Backend session changes emit `generation.stream-reset`, interrupting active temporary UI output and reloading persisted session messages without duplicating assistant messages.
