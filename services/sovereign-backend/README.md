# services/sovereign-backend/

> **Purpose:** Sovereign AI Studio local Python AI backend
> **Status:** Reserved
> **Owner Phase:** Phase 4 (foundation) and later phases
> **Runtime code allowed now:** No
> **Planned Python namespace:** `sovereign`
> **Technology:** Python + FastAPI-compatible + Uvicorn-compatible + Pydantic-compatible

---

## Purpose

This directory will contain the complete Sovereign AI Studio Python backend, responsible for:

- Sovereign Core orchestration (intent classification, planning, policy, routing, execution)
- Local model runtimes (llama.cpp-compatible, Transformers-compatible, NanoText-Core)
- External provider adapters (optional, policy-gated)
- Agent engine and manifest loading
- Tool coordination and sandboxed tool workers
- Memory services (conversation, long-term, project)
- Knowledge ingestion and RAG retrieval
- Job management and cancellation
- SQLite storage (application state, audit)
- Security policy enforcement
- Model Lab integration (ForgeMind compatibility adapter)

## Architecture References

- [`docs/sovereign/architecture/MASTER_SYSTEM_ARCHITECTURE.md`](../../docs/sovereign/architecture/MASTER_SYSTEM_ARCHITECTURE.md)
- [`docs/sovereign/architecture/AGENT_AND_ORCHESTRATION_ARCHITECTURE.md`](../../docs/sovereign/architecture/AGENT_AND_ORCHESTRATION_ARCHITECTURE.md)
- [`docs/sovereign/architecture/adr/ADR-002-LOCAL-BACKEND.md`](../../docs/sovereign/architecture/adr/ADR-002-LOCAL-BACKEND.md)
- [`docs/sovereign/architecture/adr/ADR-003-DESKTOP-BACKEND-COMMUNICATION.md`](../../docs/sovereign/architecture/adr/ADR-003-DESKTOP-BACKEND-COMMUNICATION.md)

## Security Rules

- Backend binds **only** to loopback (127.0.0.1) — never 0.0.0.0
- Backend uses an ephemeral port
- Every request requires a session authentication token
- Token held by Electron main only — never in renderer
- Backend shuts down when the desktop process closes
- `torch.load()` must use `weights_only=True` for all checkpoint loading

## Planned Python Namespace

The Python package namespace `sovereign` is reserved for this service.
Do not create any Python code using this namespace outside this directory.

## Forbidden in This Step (Phase 2 Step 7)

- Python source files (`.py`)
- `pyproject.toml`
- `requirements.txt` or requirements files
- FastAPI route definitions
- Uvicorn configuration
- Pydantic models
- Database code
- API handlers
- Worker processes
- Test files

## Future Planned Structure

```
services/sovereign-backend/
├── sovereign/
│   ├── api/
│   ├── core/
│   ├── agents/
│   ├── models/
│   ├── providers/
│   ├── tools/
│   ├── memory/
│   ├── knowledge/
│   ├── jobs/
│   ├── security/
│   ├── storage/
│   ├── audit/
│   └── model_lab/
└── tests/
```

Implementation begins in Phase 4. This file documents the boundary only.
