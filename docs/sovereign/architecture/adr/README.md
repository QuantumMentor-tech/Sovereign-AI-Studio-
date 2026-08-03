# Architecture Decision Records

> **Directory:** Architecture Decision Records (ADRs) for Sovereign AI Studio
> **Status:** Phase 1 Step 5 blueprint — all ADRs are "Accepted for architecture blueprint"

ADRs record significant architectural decisions, the context in which they were made,
the alternatives considered, and the consequences. They are immutable records — once
accepted, an ADR is only superseded by a new ADR, never modified.

| ADR | Title | Status |
|---|---|---|
| [ADR-001](ADR-001-DESKTOP-FRAMEWORK.md) | Desktop Framework: Electron + React + TypeScript + Vite | Accepted |
| [ADR-002](ADR-002-LOCAL-BACKEND.md) | Local Backend: Python + FastAPI-compatible + Uvicorn | Accepted |
| [ADR-003](ADR-003-DESKTOP-BACKEND-COMMUNICATION.md) | Desktop-Backend Communication: Authenticated loopback | Accepted |
| [ADR-004](ADR-004-LOCAL-DATABASE.md) | Local Database: SQLite with versioned migrations | Accepted |
| [ADR-005](ADR-005-MODEL-RUNTIME-ABSTRACTION.md) | Model Runtime: Provider-neutral adapter interface | Accepted |
| [ADR-006](ADR-006-AGENT-ORCHESTRATION.md) | Agent Orchestration: Sovereign Core as decomposed services | Accepted |
| [ADR-007](ADR-007-TOOL-SANDBOX.md) | Tool Sandbox: Per-permission-class isolated workers | Accepted |
| [ADR-008](ADR-008-MEMORY-AND-RAG.md) | Memory and RAG: Local-first, replaceable vector adapter | Accepted |
| [ADR-009](ADR-009-SECRETS-AND-IDENTITY.md) | Secrets: OS credential manager, never in renderer | Accepted |
| [ADR-010](ADR-010-PLUGIN-AND-MCP.md) | Plugins and MCP: Capability manifests, controlled optional integration | Accepted |
| [ADR-011](ADR-011-LEGACY-MODEL-LAB-INTEGRATION.md) | Legacy Integration: ForgeMind behind compatibility adapter | Accepted |
| [ADR-012](ADR-012-OFFLINE-FIRST-AND-NETWORK-POLICY.md) | Network Policy: Loopback-only backend, local-only mode | Accepted |
