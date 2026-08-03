# Package and Service Boundaries

> **Status:** Phase 2 Step 8 — Boundaries documented; engineering standards defined

---

## Boundary Definitions

---

### apps/desktop

| Field | Value |
|---|---|
| Type | Application |
| Responsibility | Sovereign AI Studio desktop UI and Electron process management |
| Current status | Reserved |
| Future owner phase | Phase 3 |
| Allowed dependencies | `packages/contracts`, `packages/design-system` |
| Forbidden dependencies | Service internals, `legacy/forgemind` (without adapter), provider SDKs, database adapters |

---

### services/sovereign-backend

| Field | Value |
|---|---|
| Type | Service |
| Responsibility | Python AI backend: orchestration, models, agents, tools, memory, storage |
| Current status | Reserved |
| Future owner phase | Phase 4 (foundation) and later |
| Allowed dependencies | Domain contracts, own domain modules |
| Forbidden dependencies | Electron internals, renderer code, direct legacy imports without adapter |
| Python namespace | `sovereign` (reserved, not yet created) |

---

### packages/contracts

| Field | Value |
|---|---|
| Type | Shared package |
| Responsibility | Typed IPC and API contracts between desktop and backend |
| Current status | Reserved |
| Future owner phase | Phase 3 |
| Future package name | `@sovereign/contracts` |
| Allowed dependencies | None (framework-neutral types only) |
| Forbidden dependencies | Electron, React, FastAPI, database adapters, provider SDKs |

---

### packages/design-system

| Field | Value |
|---|---|
| Type | Shared package |
| Responsibility | Accessible UI component library with design tokens |
| Current status | Reserved |
| Future owner phase | Phase 3 |
| Future package name | `@sovereign/design-system` |
| Allowed dependencies | React, accessibility libraries |
| Forbidden dependencies | Electron main, FastAPI, database, agent logic, provider SDKs |

---

### packages/agent-manifests

| Field | Value |
|---|---|
| Type | Shared package |
| Responsibility | Versioned declarative agent manifest definitions |
| Current status | Reserved |
| Future owner phase | Phase 6 (agent framework) |
| Future package name | `@sovereign/agent-manifests` |
| Allowed dependencies | `packages/contracts` (schema types only) |
| Forbidden dependencies | Concrete model runtimes, provider SDKs, tool implementations |

---

### packages/tool-manifests

| Field | Value |
|---|---|
| Type | Shared package |
| Responsibility | Versioned tool manifest definitions (no executable code) |
| Current status | Reserved |
| Future owner phase | Phase 7 (tool runtime) |
| Future package name | `@sovereign/tool-manifests` |
| Allowed dependencies | `packages/contracts` (schema types only) |
| Forbidden dependencies | Agent logic, provider SDKs, execution code |

---

### packages/shared-config

| Field | Value |
|---|---|
| Type | Shared package (development only) |
| Responsibility | Shared development configuration presets |
| Current status | Reserved |
| Future owner phase | Phase 2 Step 8 |
| Future package name | `@sovereign/shared-config` |
| Allowed dependencies | Build tools (dev only) |
| Forbidden dependencies | Runtime code of any kind |

---

### legacy/forgemind

| Field | Value |
|---|---|
| Type | Legacy system boundary |
| Responsibility | Future controlled location for ForgeMind Studio source |
| Current status | Reserved — NO source moved here yet |
| Future owner phase | Phase 15 (Model Lab Integration) or later |
| Source currently at | Repository root (`main.py`, `src/`, `tests/`, etc.) |
| Allowed access method | ForgeMind Compatibility Adapter (planned Phase 15) |
| Direct imports by new code | Forbidden without approved adapter |

---

### scripts

| Field | Value |
|---|---|
| Type | Project automation |
| Responsibility | Non-destructive development and maintenance scripts |
| Current status | Reserved |
| Future owner phase | Phase 2 Step 8 |
| Import from production | Forbidden |

---

### tooling

| Field | Value |
|---|---|
| Type | Development tooling |
| Responsibility | Custom validators, checkers, and build utilities |
| Current status | Reserved |
| Future owner phase | Phase 2 Step 8 |
| Import from production | Forbidden |

---

### tests/ (root cross-system)

| Field | Value |
|---|---|
| Type | Test boundary |
| Responsibility | Tests that span more than one component |
| Current status | Test Boundary Reserved |
| ForgeMind tests location | Repository root `tests/` (existing, separate) |
| Sub-boundaries | `integration/`, `end-to-end/`, `security/`, `performance/` |
