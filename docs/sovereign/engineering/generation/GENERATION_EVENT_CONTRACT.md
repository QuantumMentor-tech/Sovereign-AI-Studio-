# Generation Event Contract

**Phase 6, Step 36**

## 1. Event Types & Envelope

10 event types: `generation.created`, `generation.preparing`, `generation.started`, `generation.delta`, `generation.metrics`, `generation.completed`, `generation.cancelled`, `generation.failed`, `generation.snapshot`, `generation.stream-reset`.

Every envelope includes `event_id`, `event_type`, `backend_session_id`, `generation_run_id`, `session_id`, `generation_sequence`, `occurred_at`, and `payload`.

## 2. Coalescing & Parser Limits

- Coalescing target: max `20` delta events/sec, max `50 ms` delay, max `4 KiB` delta size, immediate first-token emit.
- Electron SSE parser limits: `16 KiB` line, `128 KiB` event, `256 KiB` incomplete buffer.
