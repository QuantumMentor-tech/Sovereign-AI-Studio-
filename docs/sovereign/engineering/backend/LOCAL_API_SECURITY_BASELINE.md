# Local API Security Baseline — Sovereign AI Studio Backend

## Threat Model

The backend is a local process on the same machine as the user. Threats include:
- Other local processes attempting to connect without authentication
- Confused-deputy attacks via browser or renderer content
- Token leakage through logs, environment dumps, or process arguments
- Host-header confusion attacks from proxied or spoofed requests

## Loopback Boundary

The service binds exclusively to `127.0.0.1`. Binding to `0.0.0.0`, `localhost`, or any LAN address is rejected by configuration validation before any socket is created.

## Why Loopback Alone Is Insufficient

Any process on the same machine can connect to `127.0.0.1`. Loopback binding alone does not prevent unauthorized local processes from accessing the API. Bearer authentication is therefore mandatory for all operational endpoints.

## Bearer Authentication

Protected endpoints require `Authorization: Bearer <token>`. The token is sourced from `SOVEREIGN_BACKEND_AUTH_TOKEN`. It is never accepted through CLI arguments, query parameters, or any other channel.

## Token Ownership

In Step 19, the token is supplied manually for development. In Step 20, Electron main will generate the token using `crypto.randomBytes`, pass it to the backend process via the child environment, and retain it exclusively in the main process. The renderer never receives the token.

## Token Transport

The token travels only through:
1. The `SOVEREIGN_BACKEND_AUTH_TOKEN` child-process environment variable (Step 20)
2. The `Authorization: Bearer` request header on authenticated requests

It is never included in:
- The startup descriptor (stdout)
- Log output (stderr)
- Error responses
- CLI `--help` or `version` output
- The `print-config` command (shows `[configured]` only)

## Token Logging Prohibition

Log fields containing `authorization`, `token`, `secret`, `password`, `api_key`, `cookie`, or `session` are automatically redacted by `observability/redaction.py`.

## Constant-Time Comparison

`secrets.compare_digest` is used in `security/authentication.py`. This prevents timing-based token enumeration.

## Host Validation

`middleware/host_enforcement.py` validates the `Host` header against the approved pattern `127.0.0.1` or `127.0.0.1:<port>`. Requests with any other Host are rejected with HTTP 400 before reaching route handlers. Forwarded-Host and proxy headers are not trusted.

## CORS Policy

No CORS middleware is registered. No `Access-Control-Allow-Origin` headers are emitted. The renderer must never communicate directly with the backend. Electron main owns all backend communication (Step 20).

## Request-Size Limit

`middleware/request_limits.py` enforces a 1 MiB default Content-Length ceiling. Oversized requests are rejected with HTTP 413 before the body is read.

## Security Headers

Every response includes:
- `Cache-Control: no-store`
- `Pragma: no-cache`
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: no-referrer`
- `Content-Security-Policy: default-src 'none'`

## Error Redaction

Error responses never include stack traces, Python exception class names, file paths, environment variables, or token values. The error envelope uses stable public codes only.

## Log Redaction

`observability/redaction.py` recursively redacts sensitive keys from any structured data before logging.

## API Documentation Policy

Swagger UI, ReDoc, and the OpenAPI JSON endpoint are disabled by default. They may be enabled only when `SOVEREIGN_BACKEND_ENABLE_API_DOCS=true` is set explicitly for local development. Documentation must never be enabled in production.

## Startup Descriptor Safety

The startup descriptor emitted to stdout contains host, port, pid, versions, and service name. It never contains the token, environment variables, file paths, or user information.

## Known Limitations

1. No mutual TLS — loopback-only service does not require it for Phase 4.
2. IPv6 loopback (`::1`) not enabled — reduces ambiguity for desktop integration.
3. Token must be manually supplied in Step 19. Electron-owned token generation is Step 20.
4. Single-tenant local service only — no user accounts, roles, or session management.

## Step 20 Integration Rules

- Electron main generates the token using `crypto.randomBytes(32).toString('hex')`.
- Token is passed to the backend child process via `env` only.
- Token is stored in Electron main process memory only.
- Renderer receives no token.
- Renderer does not call the backend directly.
- IPC bridge mediates all renderer-to-backend communication.
