# Sovereign AI Studio Architecture Documentation

> **Directory type:** Master system architecture blueprint
> **Status:** Phase 1 Step 5 — Architecture definition complete
> **Implementation status:** Not started — this is a blueprint only

---

## 1. Purpose

This directory contains the authoritative technical architecture for Sovereign AI Studio.
All future implementation phases must follow the designs and decisions recorded here.
No architecture in this directory has been implemented yet.

---

## 2. Architecture Documents

| Document | Contents |
|---|---|
| [`MASTER_SYSTEM_ARCHITECTURE.md`](MASTER_SYSTEM_ARCHITECTURE.md) | Executive overview, context diagram, process layers, quality attributes |
| [`PROCESS_AND_TRUST_BOUNDARIES.md`](PROCESS_AND_TRUST_BOUNDARIES.md) | All processes, trust zones, authentication, failure isolation |
| [`COMPONENT_AND_SERVICE_CATALOG.md`](COMPONENT_AND_SERVICE_CATALOG.md) | Every planned component with responsibilities, dependencies, and owner phase |
| [`DATA_AND_STORAGE_ARCHITECTURE.md`](DATA_AND_STORAGE_ARCHITECTURE.md) | Database, secrets, artifacts, audit, cache, backup, migration, retention |
| [`MODEL_AND_PROVIDER_ARCHITECTURE.md`](MODEL_AND_PROVIDER_ARCHITECTURE.md) | Model adapters, profiles, runtimes, provider gateway, routing, streaming |
| [`AGENT_AND_ORCHESTRATION_ARCHITECTURE.md`](AGENT_AND_ORCHESTRATION_ARCHITECTURE.md) | Sovereign Core, agent manifests, planning, policy, execution, recovery |
| [`TOOL_SANDBOX_AND_PLUGIN_ARCHITECTURE.md`](TOOL_SANDBOX_AND_PLUGIN_ARCHITECTURE.md) | Tool registry, permission classes, sandboxes, plugins, MCP |
| [`MEMORY_RAG_AND_KNOWLEDGE_ARCHITECTURE.md`](MEMORY_RAG_AND_KNOWLEDGE_ARCHITECTURE.md) | Memory types, ingestion, chunking, embeddings, retrieval, privacy |
| [`MODEL_LAB_INTEGRATION_ARCHITECTURE.md`](MODEL_LAB_INTEGRATION_ARCHITECTURE.md) | ForgeMind preservation, compatibility adapter, jobs, artifacts |
| [`SECURITY_PRIVACY_AND_GOVERNANCE_ARCHITECTURE.md`](SECURITY_PRIVACY_AND_GOVERNANCE_ARCHITECTURE.md) | Defense in depth, threat surfaces, secrets, privacy modes, AI safety |
| [`CROSS_PLATFORM_AND_PACKAGING_ARCHITECTURE.md`](CROSS_PLATFORM_AND_PACKAGING_ARCHITECTURE.md) | Platform adapters, packaging, installers, signing, offline bundles |
| [`FUTURE_MONOREPO_BLUEPRINT.md`](FUTURE_MONOREPO_BLUEPRINT.md) | Proposed repository structure, package ownership, dependency rules |
| [`ARCHITECTURE_REQUIREMENTS_MAPPING.md`](ARCHITECTURE_REQUIREMENTS_MAPPING.md) | Every P0 requirement mapped to architecture components |
| [`ARCHITECTURE_RISK_REGISTER.md`](ARCHITECTURE_RISK_REGISTER.md) | Architecture risks, severity, likelihood, mitigation, owner phase |
| [`ARCHITECTURE_MANIFEST.json`](ARCHITECTURE_MANIFEST.json) | Machine-readable architecture manifest |

---

## 3. Architecture Decision Records

| ADR | Decision |
|---|---|
| [`adr/ADR-001-DESKTOP-FRAMEWORK.md`](adr/ADR-001-DESKTOP-FRAMEWORK.md) | Electron + React + TypeScript + Vite |
| [`adr/ADR-002-LOCAL-BACKEND.md`](adr/ADR-002-LOCAL-BACKEND.md) | Python + FastAPI-compatible + Uvicorn |
| [`adr/ADR-003-DESKTOP-BACKEND-COMMUNICATION.md`](adr/ADR-003-DESKTOP-BACKEND-COMMUNICATION.md) | Authenticated loopback — Electron main owns session token |
| [`adr/ADR-004-LOCAL-DATABASE.md`](adr/ADR-004-LOCAL-DATABASE.md) | SQLite with versioned migrations |
| [`adr/ADR-005-MODEL-RUNTIME-ABSTRACTION.md`](adr/ADR-005-MODEL-RUNTIME-ABSTRACTION.md) | Provider-neutral model adapter interface |
| [`adr/ADR-006-AGENT-ORCHESTRATION.md`](adr/ADR-006-AGENT-ORCHESTRATION.md) | Sovereign Core as decomposed services |
| [`adr/ADR-007-TOOL-SANDBOX.md`](adr/ADR-007-TOOL-SANDBOX.md) | Per-tool permission classes with isolated workers |
| [`adr/ADR-008-MEMORY-AND-RAG.md`](adr/ADR-008-MEMORY-AND-RAG.md) | Local-first retrieval, replaceable vector adapter |
| [`adr/ADR-009-SECRETS-AND-IDENTITY.md`](adr/ADR-009-SECRETS-AND-IDENTITY.md) | OS credential manager, encrypted fallback, never in renderer |
| [`adr/ADR-010-PLUGIN-AND-MCP.md`](adr/ADR-010-PLUGIN-AND-MCP.md) | Capability-manifest plugins, MCP as controlled optional integration |
| [`adr/ADR-011-LEGACY-MODEL-LAB-INTEGRATION.md`](adr/ADR-011-LEGACY-MODEL-LAB-INTEGRATION.md) | ForgeMind behind compatibility adapter — no immediate rewrite |
| [`adr/ADR-012-OFFLINE-FIRST-AND-NETWORK-POLICY.md`](adr/ADR-012-OFFLINE-FIRST-AND-NETWORK-POLICY.md) | Loopback-only backend, local-only mode, explicit external opt-in |

---

## 4. Current Status

| Field | Value |
|---|---|
| Phase | Phase 1 |
| Step | 5 — Master System Architecture Blueprint |
| Next step | Phase 1 Step 6 — Migration Roadmap and Compatibility Contract |
| Implementation started | No |
| Monorepo created | No |
| Desktop created | No |
| Backend created | No |
| Database created | No |

---

## 5. Documentation Authority Order

For architecture questions, consult in this order:

1. Architecture Decision Records (this directory's `adr/` folder)
2. This architecture documentation directory
3. `docs/sovereign/PRODUCT_SCOPE.md` and `docs/sovereign/SUCCESS_CRITERIA_AND_KPIS.md`
4. `docs/sovereign/DECISION_LEDGER.md`
5. `docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md`
6. The existing ForgeMind Studio source code

No architecture document overrides the ForgeMind compatibility contract without an approved migration plan.
