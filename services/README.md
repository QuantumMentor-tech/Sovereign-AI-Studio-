# services/

> **Purpose:** Independently testable backend services and long-running local processes
> **Status:** Reserved
> **Owner Phase:** Phase 4 and later
> **Runtime code allowed now:** No

---

## Purpose

The `services/` directory contains independently deployable backend services.
For Sovereign AI Studio, services are local processes that communicate with the desktop
application through versioned, authenticated interfaces.

## Planned Services

| Directory | Service | Technology | Owner Phase | Status |
|---|---|---|---|---|
| `services/sovereign-backend/` | Sovereign AI backend | Python + FastAPI-compatible | Phase 4 | Reserved |

## Service Rules

- Services must expose versioned interfaces
- Services must not depend on Electron internals
- Services must not import renderer code
- Services must isolate domain logic from transport frameworks (FastAPI, Uvicorn)
- Services must be independently testable without the desktop application
- Services must follow security boundaries defined in the architecture

## Service-Specific Tests

Each service owns its tests in a `tests/` subdirectory co-located with the service.
Cross-service tests belong under root `tests/integration/`.

## Current State

No service code exists in this directory. Reserved boundary established in Phase 2 Step 7.
