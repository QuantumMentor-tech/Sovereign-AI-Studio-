# apps/

> **Purpose:** User-facing applications
> **Status:** Reserved
> **Owner Phase:** Phase 3 (desktop shell) and later
> **Runtime code allowed now:** No
> **Generated content allowed:** No
> **Private user data allowed:** No

---

## Purpose

The `apps/` directory will contain user-facing applications that are part of the
Sovereign AI Studio platform. Each application is independently deployable and
communicates with services through approved versioned contracts.

## Planned Applications

| Directory | Application | Owner Phase | Status |
|---|---|---|---|
| `apps/desktop/` | Sovereign AI Studio desktop (Electron + React + TypeScript) | Phase 3 | Reserved |

## Allowed Dependencies

Applications may depend on:
- Shared packages under `packages/`
- Versioned service contracts under `packages/contracts/`

## Forbidden Dependencies

Applications must not:
- Import service internals directly
- Import from `legacy/forgemind/` without an approved adapter
- Contain provider API keys or secrets
- Contain model training logic
- Contain unrestricted filesystem access code

## Application-Specific Tests

Each application owns its tests in a `tests/` subdirectory co-located with the application.
Cross-system tests that span applications and services belong under root `tests/`.

## Current State

No application code exists in this directory. It is a reserved boundary established in
Phase 2 Step 7.
