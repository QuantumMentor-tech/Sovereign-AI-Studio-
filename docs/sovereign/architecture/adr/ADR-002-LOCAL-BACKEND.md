# ADR-002: Local Backend

**Status:** Accepted for architecture blueprint
**Date:** 2026-08-03

## Context

Sovereign AI Studio requires a local AI backend to run model inference, orchestrate agents,
manage tools, handle memory and knowledge, and integrate with ForgeMind Studio. The backend
must be spawned and owned by the Electron main process, communicate over loopback, and be
accessible via a well-typed API.

## Decision

Use **Python** with a **FastAPI-compatible internal service design**, **Uvicorn-compatible
local server**, and **Pydantic-compatible validation**. Python is chosen primarily because
ForgeMind Studio, PyTorch, and the AI/ML ecosystem are Python-native.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Node.js backend | Cannot run PyTorch natively; would require a separate Python child process anyway |
| Rust backend | High performance but no mature PyTorch binding; adds language complexity |
| Go backend | Same PyTorch limitation; no compelling advantage over Python for this use case |
| Separate Python microservices | Unnecessary complexity for a single-user local application |

## Benefits

- Same language as ForgeMind Studio — direct import of existing modules
- PyTorch, Transformers, tokenizers, safetensors all Python-native
- FastAPI provides type-safe request validation and automatic OpenAPI documentation
- Pydantic models enforce contract at API boundary
- Uvicorn provides async streaming support for token streaming
- Background task support for long-running jobs
- Excellent ecosystem for AI tooling

## Risks

- Python startup time (mitigated by keeping backend running after launch)
- Python GIL limits true parallelism (mitigated by subprocess workers for CPU-bound tasks)
- Python dependency management complexity (mitigated by bundled Python runtime in packaging)

## Consequences

- Backend process is spawned by Electron main on startup
- Backend binds to 127.0.0.1 only — never 0.0.0.0 (enforced in ADR-003 and ADR-012)
- Uvicorn runs on an ephemeral port; port announced to Electron main via stdout
- Backend shuts down when Electron main terminates (signal or process death)
- Dependencies added only during implementation phases — not in Step 5

## Security Implications

Python process runs with user privileges. All AI operations occur locally. No public port
binding is permitted. Session authentication token is the primary access control.

## Cross-Platform Implications

Python available on all three platforms. Platform-specific differences (GPU detection,
credential store, path resolution) handled by platform adapters in the backend.

## Validation Plan

- Phase 4: Verify backend starts and stops cleanly on all three platforms
- Phase 4: Verify backend rejects requests without session token
- Phase 4: Verify backend cannot bind to non-loopback addresses

## Revisit Conditions

- Python 3.x becomes unsuitable for the target platforms
- A compelling alternative emerges with better AI ecosystem support
