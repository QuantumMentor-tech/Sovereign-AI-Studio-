# Architecture Conventions

> **Status:** Defined — Phase 2 Step 8
> **See also:** `docs/sovereign/architecture/MASTER_SYSTEM_ARCHITECTURE.md`

---

## 1. Required Layering

### Desktop Layers (apps/desktop)

```
Renderer
  ├── UI components (design system)
  ├── Feature modules (chat, model-lab, settings)
  └── Shared frontend utilities

Preload
  └── Typed bridge API (allowlisted IPC)

Electron Main
  ├── Window management
  ├── Backend lifecycle
  ├── Native OS integration
  └── Permission mediation
```

### Backend Layers (services/sovereign-backend)

```
API/Transport layer (FastAPI routes, SSE streaming)
  └── depends on →

Application Services (Sovereign Core: Intake, Planner, Policy, Router, Executor)
  └── depends on →

Domain Services (models, agents, tools, memory, storage)
  └── depends on →

Interfaces (protocols, abstract base classes)

Infrastructure Adapters (model runtimes, providers, SQLite, filesystem)
  └── implements → Interfaces
```

---

## 2. Domain Independence Rule

**Domain logic must NOT depend on:**
- FastAPI (use interfaces, not route handlers)
- Electron (use dependency injection, not direct import)
- React (never)
- SQLite directly (use repository interfaces)
- Specific provider SDKs (use provider adapter interfaces)
- Specific tool implementations (use tool contract interfaces)

**Correct pattern:**
```python
# Domain service depends on interface
class PlannerService:
    def __init__(self, model_adapter: ModelRuntimeProtocol):
        self._model = model_adapter

# Infrastructure adapter implements interface
class LlamaCppAdapter(ModelRuntimeProtocol):
    ...
```

**Wrong pattern:**
```python
# Domain service depends on concrete infrastructure
class PlannerService:
    def __init__(self):
        self._model = llama_cpp.Llama(model_path="...")  # FORBIDDEN
```

---

## 3. Service Responsibility Rules

Each service must document and enforce:

| Field | Description |
|---|---|
| Responsibility | Single, clear purpose |
| Inputs | Types and sources |
| Outputs | Types and destinations |
| Dependencies | Injected interfaces only |
| Failure behavior | What happens on error |
| Cancellation | How running work is interrupted |
| Security boundary | What this service can access |
| Test strategy | How it is tested in isolation |

---

## 4. No God Objects

Do not create:
- `SovereignManager` that owns everything
- `AgentManager` with 50 methods
- `ModelManager` that handles all model types and providers
- `AppService` that orchestrates all application behavior

**Decompose by responsibility:**

```python
# Forbidden — God object
class SovereignManager:
    def classify_intent(self): ...
    def plan_task(self): ...
    def enforce_policy(self): ...
    def route_agent(self): ...
    def execute_step(self): ...
    def validate_output(self): ...
    def recover_failure(self): ...
    def record_audit(self): ...

# Required — decomposed services
class IntentClassifier: ...
class TaskPlanner: ...
class PolicyEngine: ...
class Router: ...
class Executor: ...
class Validator: ...
class RecoveryManager: ...
class AuditRecorder: ...
```

---

## 5. Module File Responsibility

Every file must have one clear primary responsibility.

**Refactor when a module:**
- Has multiple unrelated responsibilities
- Has too many reasons to change independently
- Is difficult to test without mocking 10+ dependencies
- Contains duplicated behavior from other modules
- Has deeply nested control flow that is hard to follow
- Requires excessive mocking in tests
- Violates the dependency direction rules

**Do not enforce an arbitrary line-count limit as the only quality metric.**
A 600-line module with one clear responsibility and comprehensive tests is better than
six 100-line modules with unclear boundaries and no tests.

---

## 6. Public Interface Rules

- Public symbols must be intentionally exported
- Do not expose internal helper functions through `__init__.py` accidentally
- Internal functions use leading underscore: `_validate_payload()`
- Every public function exported from a module has a docstring
- Every public interface (Protocol or ABC) has a docstring explaining its contract

---

## 7. Dependency Direction Summary

```
apps/desktop/renderer
  ↓ depends on
packages/contracts, packages/design-system
  NOT on: services/* internals, legacy/* without adapter

apps/desktop/main
  ↓ depends on
Desktop contracts, native adapters
  NOT on: AI business logic, provider SDKs

services/sovereign-backend/api
  ↓ depends on
Application services, domain services
  NOT on: Electron, renderer, React

Application services (Sovereign Core)
  ↓ depends on
Domain service interfaces (Protocols/ABCs)
  NOT on: FastAPI, SQLite, provider SDKs, concrete runtimes

Infrastructure adapters
  ↓ implements
Domain service interfaces
  NOT on: domain logic from callers

legacy/forgemind (when migrated)
  ← accessed via ForgeMind Compatibility Adapter only
  NOT directly imported by new Sovereign code
```

Circular dependencies are forbidden at every level.
