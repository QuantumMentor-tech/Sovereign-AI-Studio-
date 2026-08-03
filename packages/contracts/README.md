# packages/contracts/

> **Purpose:** Shared typed contracts for IPC, API requests/responses, events, and schemas
> **Status:** Reserved
> **Owner Phase:** Phase 3
> **Planned Package Name:** `@sovereign/contracts`
> **Runtime code allowed now:** No

---

## Purpose

This package will define the shared typed interfaces used across the desktop application
and the Python backend. It is the single source of truth for all cross-boundary communication.

## Planned Contents

- Desktop IPC request and response types (TypeScript)
- Backend API request and response schemas (TypeScript + JSON Schema)
- Streaming event types
- Job schemas
- Agent manifest schemas
- Tool manifest schemas
- Model profile schemas
- Error codes and error response shapes
- Version handshake structures

## Boundary Rule

Contracts must **not** import:
- Electron implementations
- React components
- FastAPI route handlers
- Database adapters
- Provider SDKs
- Tool implementations
- Agent logic

Contracts are pure type definitions and schema documents — no business logic.

## Current State

No contract definitions exist. Reserved boundary established in Phase 2 Step 7.
