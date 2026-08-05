# Sovereign AI Studio — Python Backend Engineering

This directory contains the engineering documentation for the Sovereign AI Studio local Python backend service.

## Documents

| Document | Purpose |
|---|---|
| [BACKEND_SERVICE_ARCHITECTURE.md](BACKEND_SERVICE_ARCHITECTURE.md) | Service architecture, trust boundary, and component responsibilities |
| [LOCAL_API_SECURITY_BASELINE.md](LOCAL_API_SECURITY_BASELINE.md) | Security baseline, threat model, and authentication policy |
| [BACKEND_CONFIGURATION_CONTRACT.md](BACKEND_CONFIGURATION_CONTRACT.md) | Environment variable contract and configuration defaults |
| [BACKEND_STARTUP_PROTOCOL.md](BACKEND_STARTUP_PROTOCOL.md) | Startup descriptor protocol for Electron integration |
| [BACKEND_ERROR_AND_LOGGING_STANDARD.md](BACKEND_ERROR_AND_LOGGING_STANDARD.md) | Error envelope schema and structured logging standard |
| [BACKEND_TEST_BASELINE.md](BACKEND_TEST_BASELINE.md) | Test strategy and baseline |
| [PYTHON_BACKEND_FOUNDATION_MANIFEST.json](PYTHON_BACKEND_FOUNDATION_MANIFEST.json) | Machine-readable backend foundation status |

## Current Status

**Phase 4 Step 19** — Python backend service foundation implemented.

The backend runs as a standalone process on `127.0.0.1` with an OS-assigned ephemeral port. It requires a bearer token for protected endpoints and emits a versioned readiness descriptor to stdout.

**The desktop application does not yet start or connect to this backend.** That integration belongs to Phase 4 Step 20.

## Backend Source

```
services/sovereign-backend/
├── src/sovereign_backend/   — production Python package
├── tests/                   — backend tests (224 tests)
└── scripts/                 — verification and smoke test scripts
```
