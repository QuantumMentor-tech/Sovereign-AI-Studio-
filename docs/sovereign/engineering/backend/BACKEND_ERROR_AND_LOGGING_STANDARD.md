# Backend Error and Logging Standard — Sovereign AI Studio

## Error Envelope

All API error responses use this normalized shape:

```json
{
  "error": {
    "code": "authentication_failed",
    "message": "Authentication is required.",
    "request_id": "550e8400-e29b-41d4-a716-446655440000",
    "details": null
  }
}
```

## Error Codes

| Code | HTTP Status | Description |
|---|---|---|
| `authentication_failed` | 401 | Missing, malformed, or wrong bearer token |
| `invalid_request` | 400 | Malformed or disallowed request |
| `request_too_large` | 413 | Content-Length exceeds limit |
| `host_not_allowed` | 400 | Host header not approved loopback form |
| `not_found` | 404 | Resource not found |
| `method_not_allowed` | 405 | HTTP method not supported |
| `validation_failed` | 422 | Pydantic request validation error |
| `service_not_ready` | 503 | Service not yet ready |
| `internal_error` | 500 | Unhandled internal exception |

## Request IDs

Every request is assigned a UUID4 request ID by `RequestContextMiddleware`. It is:
- Returned in the `X-Request-ID` response header
- Included in the error envelope `request_id` field
- Included in structured log events

Caller-provided IDs are accepted if they match `^[a-zA-Z0-9_-]{1,64}$`. Others are replaced with a generated UUID.

## Client-Safe Messages

Error messages are pre-defined safe strings. They do not include:
- Internal exception messages
- Python class names
- File paths
- Stack traces
- Environment values
- Token content

## Internal Errors

Unhandled exceptions return HTTP 500 with code `internal_error` and message `"An internal service error occurred."` The exception type (not message or traceback) is logged to stderr only.

## Validation Errors

Pydantic validation failures return HTTP 422 with code `validation_failed`. No field-level detail is returned to avoid leaking internal schema structure.

## Authentication Errors

All authentication failures (missing header, wrong scheme, empty token, wrong token) return the same HTTP 401 response with code `authentication_failed`. The message is `"Authentication is required."` Non-enumerating by design.

## Structured Logging

One JSON object per line emitted to stderr. Safe fields:

| Field | Description |
|---|---|
| `timestamp` | ISO 8601 formatted time |
| `level` | Log level (DEBUG/INFO/WARNING/ERROR/CRITICAL) |
| `service` | Always `sovereign-backend` |
| `backend_version` | Service version |
| `event` | Human-readable event description |
| `pid` | Process ID |
| `request_id` | Request correlation ID (when available) |
| `method` | HTTP method (when applicable) |
| `path` | URL path only (never query string) |
| `status_code` | HTTP status (when applicable) |
| `duration_ms` | Request duration in milliseconds |
| `error_code` | Public error code (when applicable) |
| `bound_port` | Port at startup event only |

## Forbidden Log Fields

These fields must never appear in log output:
- `Authorization` header value
- Authentication token
- Request body content
- Response body content
- Query string parameters
- Environment variable values
- User home directory
- Full process arguments
- Private file paths

## Redaction

`observability/redaction.py` applies case-insensitive key-based redaction. Keys matching `authorization`, `token`, `secret`, `password`, `api_key`, `apikey`, `credential`, `cookie`, or `session` are replaced with `[REDACTED]`.

## Stdout and Stderr Separation

- **stdout**: Startup descriptor only (`SOVEREIGN_BACKEND_READY ...`). Flushed immediately.
- **stderr**: All structured JSON log events. Never contains the startup descriptor.

## Access-Log Policy

Uvicorn's default access log is disabled (`access_log=False`). The `RequestContextMiddleware` emits a safe structured completion event for each request. This event includes method, path (no query), status code, duration, and request ID — nothing else.

## Retention Boundary

Log output is written to stderr and not retained by the backend itself. Log storage and rotation are the responsibility of the process manager (Electron main in Step 20+).

## Future Local Log Storage

Persistent log storage to SQLite or a local file may be added in a later phase under the observability roadmap.
