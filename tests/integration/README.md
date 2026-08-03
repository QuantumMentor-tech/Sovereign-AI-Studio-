# tests/integration/

> **Purpose:** Cross-component integration tests spanning desktop, backend, and other services
> **Status:** Test Boundary Reserved
> **Owner Phase:** Phase 10 (alpha) and later

---

## Purpose

Integration tests in this directory verify that multiple Sovereign AI Studio components
work together correctly. These are not unit tests for a single component — they test
the contracts and communication between components.

## Planned Test Areas

- Desktop-to-backend communication (authenticated loopback HTTP)
- Backend-to-database operations (SQLite schema and repository behavior)
- Model runtime adapter integration
- Provider adapter integration (with mocked external endpoints)
- Tool execution with permission enforcement
- Memory and retrieval pipeline
- Model Lab (ForgeMind) adapter operations
- Job lifecycle (queued → running → completed / cancelled)

## Current State

No integration tests exist. Test boundary reserved in Phase 2 Step 7.
