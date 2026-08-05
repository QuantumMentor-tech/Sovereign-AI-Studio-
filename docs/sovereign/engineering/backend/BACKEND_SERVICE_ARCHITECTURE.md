# Backend Service Architecture — Sovereign AI Studio

## Executive Summary

The Sovereign AI Studio Python backend is a local-only ASGI service built with FastAPI, Uvicorn, and Pydantic. It runs on `127.0.0.1` with an OS-assigned ephemeral port, requires bearer-token authentication for protected endpoints, and emits a versioned startup descriptor to stdout for process discovery by Electron (Step 20).

## Service Responsibilities (Step 19)

- Serve a minimal liveness endpoint (`GET /-/live`)
- Serve an authenticated readiness endpoint (`GET /api/v1/health/ready`)
- Serve an authenticated safe runtime metadata endpoint (`GET /api/v1/meta/runtime`)
- Enforce loopback-only binding
- Enforce bearer-token authentication
- Enforce Host header validation
- Enforce request-size limits
- Emit structured JSON logs to stderr
- Emit a machine-readable startup descriptor to stdout

## Trust Boundary

The backend binds exclusively to `127.0.0.1`. Requests from other network interfaces are rejected at the OS level by the bind address. The Host header is additionally validated to prevent header-based confusion. Bearer tokens are compared in constant time.

## Architecture Diagram

```
Electron Main, Step 20
      │
      │ future authenticated loopback request
      ▼
127.0.0.1 : ephemeral port
      │
      ▼
Uvicorn Server
      │
      ▼
FastAPI Application
   ├── Security Middleware (Host enforcement)
   ├── Request Context Middleware (Request ID)
   ├── Request Limits Middleware (size protection)
   ├── Security Headers Middleware
   ├── Error Handlers
   └── Versioned API Router
         ├── GET /-/live         (public)
         ├── GET /api/v1/health/ready     (authenticated)
         └── GET /api/v1/meta/runtime     (authenticated)
```

## Application Factory

`create_app(settings)` in `app.py` assembles the application without side effects. Importing the module does not start a server or bind a socket.

## Lifespan

`lifecycle.py` provides the FastAPI lifespan context manager. Validates configuration on startup, marks service ready, marks service stopping/stopped on shutdown.

## Configuration

Loaded from `SOVEREIGN_BACKEND_*` environment variables via `config.py`. Token is stored as `pydantic.SecretStr` and removed from `os.environ` after loading.

## Authentication

`security/authentication.py` parses `Authorization: Bearer <token>` headers and compares using `secrets.compare_digest`. Returns consistent non-enumerating error messages.

## Request Context

`middleware/request_context.py` assigns or accepts a caller-provided request ID, attaches it to request state, and returns it in the `X-Request-ID` response header.

## API Routing

Routes are defined in `api/routes/` and registered via `api/router.py`. The API prefix is `/api/v1`. Route count: 1 public, 2 protected.

## Error Handling

All errors return a normalized envelope: `{"error": {"code": "...", "message": "...", "request_id": "..."}}`. No stack traces. No Python exception class names.

## Logging

Structured JSON to stderr. Request bodies, query strings, authorization headers, and environment values are never logged. Startup descriptor goes to stdout.

## Socket Binding

`server.py` pre-binds a socket to read the actual OS-assigned port, emits the startup descriptor, then starts Uvicorn on the same host:port.

## Startup Descriptor

```
SOVEREIGN_BACKEND_READY {"startup_protocol_version":"1.0","service":"sovereign-backend","host":"127.0.0.1","port":49152,"pid":12345,"backend_version":"0.1.0","api_protocol_version":"1.0"}
```

## Shutdown

Handles SIGTERM/KeyboardInterrupt. Marks service stopping → stopped. No orphan processes.

## Package Boundaries

Backend source imports only: fastapi, uvicorn, pydantic, starlette, Python stdlib. No desktop imports. No ForgeMind imports.

## Desktop Integration Boundary

**Step 19 does not implement Electron-owned backend lifecycle or desktop-to-backend communication.** That is Phase 4 Step 20.

## Deferred Capabilities

- Database (SQLite)
- Persistent preferences
- Model runtime adapters
- Provider SDKs
- Agent engine
- Tool runtime
- Memory and RAG
- Model Lab integration

## Testing

224 backend unit and integration tests. Subprocess smoke test verifies real startup, liveness, authentication, metadata, and shutdown.
