# tests/end-to-end/

> **Purpose:** Full user-workflow end-to-end tests across desktop and backend
> **Status:** Test Boundary Reserved
> **Owner Phase:** Phase 10 (alpha) and later
> **Planned Technology:** Playwright

---

## Purpose

End-to-end tests in this directory simulate complete user workflows through the
Sovereign AI Studio desktop application, verifying that all components work together
from the user's perspective.

## Planned Test Workflows

- Application launch and workspace creation
- Local model discovery and loading
- Chat conversation with local model
- Agent task with approval gate
- Tool execution with permission check
- Memory management (save, inspect, delete)
- Provider configuration (with mock provider)
- Local-only mode verification (no external requests)
- Emergency stop during active agent operation
- Model Lab dataset preparation workflow
- Training job launch and cancellation

## Current State

No end-to-end tests exist. No Playwright dependency has been added.
Test boundary reserved in Phase 2 Step 7.
