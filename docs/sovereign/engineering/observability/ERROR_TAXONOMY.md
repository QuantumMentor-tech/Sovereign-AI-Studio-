# Error Taxonomy

**Step 24**

## Categories

| Category | Description | Retryable? |
|---|---|---|
| authentication | Bad token or missing credentials | No |
| authorization | Host or access policy violation | No |
| validation | Bad request payload or parameters | No |
| not-found | Resource not found | No |
| conflict | Idempotency or state conflict | No |
| capacity | Queue full, result too large | Yes (queue_full) |
| timeout | Request or job timeout | Yes |
| cancellation | Job was cancelled | No |
| unavailable | Service not ready or shutting down | Conditional |
| dependency | Database not configured, stream disconnected | Conditional |
| protocol | Version or identity mismatch | No |
| integrity | Result validation failure | No |
| internal | Unhandled internal error | No |

## Error Envelope Shape (Step 24)

```json
{
  "error": {
    "code": "job_queue_full",
    "category": "capacity",
    "message": "The job queue is full. Please try again.",
    "retryable": true,
    "request_id": "req-uuid",
    "correlation_id": "corr-uuid"
  }
}
```

## Retryable Codes

- `job_queue_full` — temporary capacity, retry after a delay
- `backend_request_timeout` — transient timeout
- `backend_unavailable` — backend restarting
- `event_stream_disconnected` — stream reconnecting
- `service_not_ready` — backend still starting
