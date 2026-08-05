# services/sovereign-backend

> **Purpose:** Sovereign AI Studio local Python backend service  
> **Status:** Phase 4 Step 19 — Foundation implemented  
> **Package:** `sovereign_backend` (src layout)  
> **Technology:** Python 3.14, FastAPI 0.115, Uvicorn 0.34, Pydantic 2.13

---

## Purpose

This service provides the local Python API for Sovereign AI Studio. It runs on `127.0.0.1` with an OS-assigned ephemeral port and communicates only over the loopback interface.

## Current Status

Phase 4 Step 19 complete. The following is implemented:
- Secure FastAPI application with loopback-only binding
- Bearer-token authentication with constant-time comparison
- OS-assigned ephemeral port with pre-bound socket
- Machine-readable startup descriptor (stdout)
- Structured JSON logging (stderr)
- Public liveness endpoint
- Authenticated readiness endpoint
- Authenticated runtime metadata endpoint
- CLI commands: serve, doctor, version, print-config
- 224 backend tests

**The desktop application does not start or connect to this backend in Step 19.** Desktop integration is Phase 4 Step 20.

## Python Version

**3.14.6** — pinned by `.python-version` at the repository root.

## Technology Stack

| Component | Package | Version |
|---|---|---|
| Web framework | FastAPI | 0.115.14 |
| ASGI server | Uvicorn | 0.34.3 |
| Data validation | Pydantic | 2.13.4 |
| Test client | Starlette TestClient | (included) |
| Test runner | pytest | 9.1.1 |

## Directory Structure

```
services/sovereign-backend/
├── pyproject.toml          — project manifest
├── uv.lock                 — locked dependencies
├── README.md               — this file
├── src/
│   └── sovereign_backend/  — production package
│       ├── __init__.py
│       ├── __main__.py     — python -m sovereign_backend entry
│       ├── app.py          — FastAPI application factory
│       ├── cli.py          — CLI commands
│       ├── config.py       — environment configuration
│       ├── constants.py    — stable service constants
│       ├── lifecycle.py    — lifespan manager
│       ├── server.py       — Uvicorn runner with pre-bound socket
│       ├── state.py        — runtime state
│       ├── version.py      — version constants
│       ├── api/            — routes and dependencies
│       ├── errors/         — error codes, models, handlers
│       ├── middleware/     — request context, limits, host, headers
│       ├── models/         — Pydantic response models
│       ├── observability/  — logging and redaction
│       └── security/       — authentication and network policy
├── tests/                  — 224 tests
└── scripts/
    ├── verify_backend.py   — verification checks
    └── smoke_backend.py    — subprocess smoke test
```

## Configuration

Set these environment variables before running:

| Variable | Required | Default | Description |
|---|---|---|---|
| `SOVEREIGN_BACKEND_AUTH_TOKEN` | **Yes** | — | Bearer token (min 32 chars) |
| `SOVEREIGN_BACKEND_HOST` | No | `127.0.0.1` | Bind host (must be loopback) |
| `SOVEREIGN_BACKEND_PORT` | No | `0` | Port (0 = ephemeral) |
| `SOVEREIGN_BACKEND_LOG_LEVEL` | No | `INFO` | Logging level |
| `SOVEREIGN_BACKEND_ENABLE_API_DOCS` | No | `false` | Enable Swagger/ReDoc |

## Authentication

Every protected endpoint requires `Authorization: Bearer <token>`. The token is read from `SOVEREIGN_BACKEND_AUTH_TOKEN` only — never from CLI arguments.

## Local Network Boundary

The service binds **only** to `127.0.0.1`. Host headers are validated. Proxy headers are not trusted. CORS is disabled.

## Development Installation

```bash
cd services/sovereign-backend
uv sync
```

## Doctor Command

```bash
# PowerShell
$env:SOVEREIGN_BACKEND_AUTH_TOKEN = "your-token-at-least-32-chars"
uv run --project services/sovereign-backend python -m sovereign_backend doctor

# POSIX
SOVEREIGN_BACKEND_AUTH_TOKEN="your-token-at-least-32-chars" \
  uv run --project services/sovereign-backend python -m sovereign_backend doctor
```

## Serve Command

```bash
$env:SOVEREIGN_BACKEND_AUTH_TOKEN = "your-token-at-least-32-chars"
uv run --project services/sovereign-backend python -m sovereign_backend serve
```

## Ephemeral Port Behavior

With `SOVEREIGN_BACKEND_PORT=0` (default), the OS assigns any available port. The actual port is reported in the startup descriptor emitted to stdout.

## Startup Descriptor

On successful startup, exactly one line is written to **stdout**:

```
SOVEREIGN_BACKEND_READY {"startup_protocol_version":"1.0","service":"sovereign-backend","host":"127.0.0.1","port":56789,"pid":12345,"backend_version":"0.1.0","api_protocol_version":"1.0"}
```

All log output goes to **stderr**.

## API Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/-/live` | None | Minimal liveness |
| GET | `/api/v1/health/ready` | Bearer | Authenticated readiness |
| GET | `/api/v1/meta/runtime` | Bearer | Safe runtime metadata |

## API Documentation Policy

Swagger UI, ReDoc, and the OpenAPI JSON are **disabled by default**. Enable for development only:

```bash
$env:SOVEREIGN_BACKEND_ENABLE_API_DOCS = "true"
```

## Testing

```bash
# Unit and integration tests
uv run --project services/sovereign-backend pytest -p no:cacheprovider services/sovereign-backend/tests

# Smoke test (starts real process)
uv run --project services/sovereign-backend python services/sovereign-backend/scripts/smoke_backend.py
```

## Smoke Test

`scripts/smoke_backend.py` generates a temporary token, starts the backend, reads the startup descriptor, calls all endpoints, verifies auth, checks for token leakage, and terminates cleanly.

## Logging

Structured JSON to stderr. No request bodies, query strings, authorization headers, or environment values are logged. The `observability/redaction.py` module redacts sensitive keys automatically.

## Security

- Loopback-only: `127.0.0.1` exclusively
- Host header validated on every request
- Bearer authentication on protected routes
- Constant-time token comparison (`secrets.compare_digest`)
- No CORS
- No proxy-header trust
- Request-size enforcement (1 MiB default)
- Security headers on all responses
- API docs disabled by default

## Current Limitations

- Desktop does not start or connect to this backend (Step 20 scope)
- No database, no persistence
- No models, providers, agents, tools, memory, or RAG
- Token must be manually supplied for development
- IPv6 loopback not enabled

## Step 20 Boundary

Phase 4 Step 20 will add:
- Electron-owned backend lifecycle (spawn, monitor, shutdown)
- Token generation by Electron main using `crypto.randomBytes`
- Authenticated desktop-to-backend requests via IPC bridge
- Desktop startup status in the Dashboard
