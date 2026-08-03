# Dependency Direction Rules

> **Status:** Phase 2 Step 8 — Rules documented, enforcement active from Phase 2 Step 8

---

## 1. Core Rules

These rules are **binding** on all Sovereign AI Studio development. Violations require
an Architecture Decision Record and project-owner approval.

### Application Rules

- Applications (`apps/`) **may** depend on shared packages (`packages/`)
- Applications **may not** import service internals directly
- Applications communicate with services only through approved versioned contracts

### Renderer Rules

- Renderer code **may not** import Electron main process internals
- Renderer code **may not** import Node.js APIs directly
- Renderer code communicates with Electron main only through the typed preload bridge
- Renderer code **may not** hold provider API keys or authentication secrets

### Service Rules

- Services (`services/`) **may** depend on domain contracts from `packages/contracts/`
- Domain logic (core business rules) **may not** depend on FastAPI or Uvicorn
- Domain logic **may not** depend on Electron internals
- Provider adapters **may not** contain business logic

### Package Rules

- Packages (`packages/`) **may not** depend on applications (`apps/`)
- Packages **may not** depend on concrete service implementations
- Shared contracts must remain implementation-neutral (no Electron, no FastAPI)

### Agent and Tool Rules

- Agents **must** depend on agent contract interfaces, not concrete model runtimes
- Agents **must** depend on tool contract interfaces, not tool implementations
- Tools **must** depend on tool contracts, not agent implementations
- Storage adapters **must** implement repository interfaces, not depend on callers

### Legacy Rules

- ForgeMind integration **must** use the ForgeMind Compatibility Adapter boundary
- New Sovereign code **must not** import `src.model`, `src.train`, or other ForgeMind
  internals directly — even while ForgeMind is at the repository root
- Exception: The adapter itself imports ForgeMind modules directly (adapter is the boundary)

### Tooling Rules

- Tooling (`tooling/`) **must not** be imported by production runtime code
- Scripts (`scripts/`) **must not** be imported by production runtime code
- Test utilities **may not** import from production internals except through public interfaces

### Circular Dependencies

Circular dependencies between any two modules, packages, or services are **forbidden**.

---

## 2. Dependency Direction Diagram

```mermaid
graph TB
    subgraph "User-Facing"
        APP["apps/desktop\n(Electron + React)"]
    end

    subgraph "Shared"
        CON["packages/contracts\n(Types only)"]
        DS["packages/design-system\n(UI components)"]
        AM["packages/agent-manifests\n(Manifest JSON)"]
        TM["packages/tool-manifests\n(Manifest JSON)"]
        SC["packages/shared-config\n(Dev config)"]
    end

    subgraph "Services"
        BK["services/sovereign-backend\n(Python AI backend)"]
    end

    subgraph "Legacy Boundary"
        LF["legacy/forgemind\n(Future ForgeMind location)"]
        FA["ForgeMind Compatibility\nAdapter (planned)"]
    end

    subgraph "Development Only"
        TO["tooling/\n(Dev tools)"]
        SC2["scripts/\n(Automation)"]
        XT["tests/\n(Cross-system)"]
    end

    APP --> CON
    APP --> DS
    BK --> CON
    BK --> AM
    BK --> TM
    FA --> LF
    BK --> FA

    style LF fill:#ffe0b2
    style FA fill:#ffe0b2

    %% Forbidden arrows (shown as X in documentation)
    %% APP must NOT depend on BK internals
    %% APP must NOT depend on LF without FA
    %% CON must NOT depend on APP or BK
    %% TO and SC2 must NOT be imported by APP or BK
```

---

## 3. Cross-Boundary Exception Process

If an exception to the dependency rules is needed:

1. Create a new Architecture Decision Record in `docs/sovereign/architecture/adr/`
2. Document: what the exception is, why it is needed, what risk it introduces
3. Document the mitigation or future refactor plan
4. Get project-owner approval
5. Record the decision in `docs/sovereign/DECISION_LEDGER.md`

No exception may be implemented without an approved ADR.

---

## 4. Enforcement

Automated enforcement is added in Phase 2 Step 8 (Coding Standards) using:
- TypeScript path alias configuration
- Import linting rules (`eslint-plugin-import`, `@typescript-eslint/no-restricted-imports`)
- Python module boundary checks
- Architecture tests in `tooling/`

In Phase 2 Step 7, the rules are documented but not yet automatically enforced.
