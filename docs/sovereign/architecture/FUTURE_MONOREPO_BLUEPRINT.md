# Future Monorepo Blueprint

> **Status:** Blueprint — Phase 1 Step 5
> **Implementation:** Phase 2, Step 7 — Sovereign AI Studio Monorepo Structure
> This is a documentation-only blueprint. No directories are created in this step.

---

## 1. Proposed Repository Tree

```
sovereign-ai-studio/
├── apps/
│   └── desktop/                         # Electron + React + TypeScript desktop app
│       ├── src/
│       │   ├── main/                    # Electron main process
│       │   │   ├── index.ts             # Entry point
│       │   │   ├── backend-manager.ts   # Python backend lifecycle
│       │   │   ├── session-token.ts     # Session token management
│       │   │   ├── window-manager.ts    # Window lifecycle
│       │   │   ├── native-menus.ts      # OS-specific menus
│       │   │   └── auto-updater.ts      # Update orchestration
│       │   ├── preload/                 # Preload bridge (typed allowlist)
│       │   │   └── bridge.ts            # Typed API surface for renderer
│       │   └── renderer/                # React application
│       │       ├── app.tsx              # Root component
│       │       ├── pages/               # Route-level components
│       │       ├── components/          # Reusable UI components
│       │       ├── store/               # View state management
│       │       ├── hooks/               # Custom React hooks
│       │       └── assets/              # Static assets
│       ├── tests/
│       │   ├── unit/                    # Vitest unit tests
│       │   ├── component/               # React Testing Library
│       │   ├── e2e/                     # Playwright end-to-end
│       │   └── visual/                  # Visual regression baselines
│       ├── package.json
│       ├── vite.config.ts
│       └── electron-builder.config.js   # Packaging config (Phase 18)
│
├── services/
│   └── sovereign-backend/               # Python AI backend
│       ├── sovereign/
│       │   ├── api/                     # FastAPI-compatible route handlers
│       │   │   ├── routes/              # Route modules
│       │   │   └── middleware/          # Auth, CORS (loopback), logging
│       │   ├── core/                    # Sovereign Core services
│       │   │   ├── intake.py            # Request normalization
│       │   │   ├── intent.py            # Intent classifier
│       │   │   ├── planner.py           # Task planner
│       │   │   ├── policy.py            # Policy engine
│       │   │   ├── router.py            # Agent/model router
│       │   │   ├── confidence.py        # Confidence evaluator
│       │   │   ├── executor.py          # Plan executor
│       │   │   ├── validator.py         # Output validator
│       │   │   ├── recovery.py          # Recovery manager
│       │   │   └── audit.py             # Audit recorder
│       │   ├── agents/                  # Agent engine and manifests
│       │   │   ├── engine.py            # Agent loader and executor
│       │   │   ├── registry.py          # Agent registry
│       │   │   └── manifests/           # YAML/JSON agent manifests
│       │   ├── models/                  # Model runtime adapters
│       │   │   ├── adapter.py           # Neutral model interface
│       │   │   ├── registry.py          # Model registry
│       │   │   ├── local/               # Local runtime implementations
│       │   │   └── profiles/            # Model profile definitions
│       │   ├── providers/               # External provider adapters
│       │   │   ├── gateway.py           # Provider gateway
│       │   │   ├── base.py              # Provider adapter base class
│       │   │   ├── openai_compat.py     # OpenAI-compatible adapter
│       │   │   └── privacy.py           # Provider privacy recorder
│       │   ├── tools/                   # Tool runtime
│       │   │   ├── registry.py          # Tool registry
│       │   │   ├── permissions.py       # Permission class enforcement
│       │   │   ├── file_tools.py        # File operations
│       │   │   ├── terminal.py          # Sandboxed terminal
│       │   │   ├── git_tools.py         # Git operations
│       │   │   └── research.py          # Web search / browser
│       │   ├── memory/                  # Memory services
│       │   │   ├── conversation.py      # Session memory
│       │   │   ├── long_term.py         # User-approved persistent memory
│       │   │   ├── project.py           # Project-scoped memory
│       │   │   └── working.py           # Agent workflow memory
│       │   ├── knowledge/               # Knowledge and RAG
│       │   │   ├── ingestion.py         # Document ingestion pipeline
│       │   │   ├── chunker.py           # Text chunking
│       │   │   ├── embedder.py          # Embedding adapter
│       │   │   ├── index.py             # Vector + keyword index
│       │   │   └── retrieval.py         # Hybrid retrieval + reranking
│       │   ├── jobs/                    # Job management
│       │   │   ├── manager.py           # Job lifecycle
│       │   │   ├── queue.py             # Job queue
│       │   │   └── cancellation.py      # Cancellation tokens
│       │   ├── security/                # Security services
│       │   │   ├── tokens.py            # Session token validation
│       │   │   ├── permissions.py       # Permission registry
│       │   │   ├── injection.py         # Prompt injection defense
│       │   │   ├── exfiltration.py      # Data exfiltration guard
│       │   │   └── emergency.py         # Emergency stop
│       │   ├── storage/                 # Database and artifact storage
│       │   │   ├── database.py          # SQLite connection + migrations
│       │   │   ├── secrets.py           # Credential store abstraction
│       │   │   ├── artifacts.py         # Filesystem artifact store
│       │   │   ├── audit_store.py       # Audit event store
│       │   │   └── migrations/          # Versioned SQL migrations
│       │   ├── audit/                   # Audit and observability
│       │   │   ├── recorder.py          # Audit event recorder
│       │   │   └── exporter.py          # Diagnostic export
│       │   └── model_lab/               # ForgeMind integration
│       │       ├── adapter.py           # ForgeMind compatibility adapter
│       │       ├── api.py               # Model Lab API
│       │       └── jobs.py              # Model Lab job definitions
│       └── tests/
│           ├── unit/                    # pytest unit tests
│           ├── integration/             # Backend integration tests
│           ├── security/                # Security policy tests
│           └── model_lab/               # ForgeMind adapter tests
│
├── packages/
│   ├── contracts/                       # Shared TypeScript + JSON schemas
│   │   ├── api-types.ts                 # Request/response types
│   │   ├── agent-types.ts               # Agent manifest types
│   │   ├── tool-types.ts                # Tool manifest types
│   │   └── event-types.ts               # Streaming event types
│   ├── design-system/                   # Reusable UI component library
│   ├── agent-manifests/                 # Agent manifest definitions
│   ├── tool-manifests/                  # Tool manifest definitions
│   └── shared-config/                   # Shared configuration schemas
│
├── legacy/
│   └── forgemind/                       # ForgeMind Studio (preserved as-is)
│       └── ...                          # Exact existing content, unchanged
│
├── docs/                                # Documentation (current docs/ structure)
│   ├── legacy/
│   ├── sovereign/
│   └── ...
│
├── scripts/
│   ├── dev-setup.sh / dev-setup.ps1    # Developer environment setup
│   ├── start-dev.sh / start-dev.ps1    # Start development environment
│   └── build.sh / build.ps1            # Production build
│
├── tests/
│   ├── integration/                     # Cross-service integration tests
│   ├── end-to-end/                      # Playwright E2E tests
│   ├── security/                        # Security policy tests
│   └── performance/                     # Performance benchmarks
│
└── tooling/
    ├── eslint/                          # ESLint configuration
    ├── prettier/                        # Prettier configuration
    └── pytest/                          # Shared pytest configuration
```

---

## 2. Package Ownership Rules

| Directory | Owns | Must Not Depend On |
|---|---|---|
| `apps/desktop/renderer` | View, UI state | Backend internals, provider SDKs, agent logic |
| `apps/desktop/preload` | Typed bridge API | Backend internals, provider secrets |
| `apps/desktop/main` | Desktop lifecycle, backend process | AI business logic |
| `services/sovereign-backend/api` | Route handlers | Domain service internals |
| `services/sovereign-backend/core` | Orchestration | FastAPI, Electron |
| `services/sovereign-backend/providers` | Provider adapters | Core business logic |
| `services/sovereign-backend/tools` | Tool implementations | Provider adapters |
| `services/sovereign-backend/model_lab` | ForgeMind adapter | Direct ForgeMind module imports only through adapter |
| `packages/contracts` | Shared types | Any implementation package |
| `legacy/forgemind` | ForgeMind source (unchanged) | Nothing Sovereign |

---

## 3. Dependency Direction Rules

```
Renderer
  └─ depends on → Contracts (types only)
  └─ must NOT depend on → Backend internals, provider SDKs

Electron Main
  └─ depends on → Desktop contracts, native OS adapters
  └─ must NOT depend on → AI business logic, provider SDKs

Backend API
  └─ depends on → Domain services (Sovereign Core, agents, models, tools)
  └─ must NOT depend on → Electron, renderer internals

Sovereign Core
  └─ depends on → Model adapter interface, agent interface, tool interface
  └─ must NOT depend on → Concrete model runtimes, concrete providers, FastAPI

Provider Adapters
  └─ depends on → Provider interface contract
  └─ must NOT depend on → Business logic, core services

Agents
  └─ depends on → Agent contract, tool contract, model interface
  └─ must NOT depend on → Concrete providers, concrete tools

Model Lab Adapter
  └─ depends on → ForgeMind modules (direct import)
  └─ must NOT depend on → Sovereign Core internals

Plugins
  └─ depends on → Plugin capability contract
  └─ must NOT depend on → Backend internals, other plugins

Security Policy
  └─ enforced at → Every boundary (API gateway, policy engine, tool worker)
  └─ must NOT be → Only in UI or only in one layer
```

---

## 4. Naming Rules

| Category | Convention |
|---|---|
| Python packages | `snake_case` |
| TypeScript packages | `kebab-case` |
| Component IDs | `SVC-<LAYER>-<NUMBER>` |
| Agent IDs | `sovereign.<domain>` |
| Tool IDs | `<category>.<operation>` |
| ADR files | `ADR-<NNN>-<KEBAB-TITLE>.md` |
| Migration files | `<VERSION>_<description>.sql` |
| Test files | `test_*.py` (Python), `*.test.ts` (TypeScript) |
| Environment-specific config | `config.<env>.json` (never checked in with secrets) |

---

## 5. Legacy Placement

`legacy/forgemind/` holds the complete ForgeMind Studio source exactly as audited.
- Contents are never modified without a formal migration plan
- The `FORGEMIND_COMPATIBILITY_CONTRACT.md` applies to all contents
- The ForgeMind CLI remains callable from this location
- The ForgeMind test suite runs from this location unchanged
- The ForgeMind Compatibility Adapter in `services/sovereign-backend/model_lab/adapter.py`
  imports from this location

---

## 6. Migration Notes

This blueprint structure is implemented in Phase 2 Step 7. Key migration steps:
1. Create monorepo directory structure (Phase 2 Step 7)
2. Move ForgeMind Studio to `legacy/forgemind/` (Phase 2 Step 7 + Phase 1 Step 6 plan)
3. Update all internal path references (Phase 2 Step 7)
4. Confirm ForgeMind test suite still passes from new location
5. Update compatibility contract with new path references

---

## Phase 2 Step 7 Implementation Status

**Date:** 2026-08-03
**Status:** Directory skeleton created — workspace not yet bootstrapped

### Directories Now Created

The following reserved directory boundaries now exist in the repository:

- `apps/` + `apps/desktop/`
- `services/` + `services/sovereign-backend/`
- `packages/` + all five sub-packages
- `legacy/` + `legacy/forgemind/` (no ForgeMind source moved)
- `scripts/`
- `tooling/`
- `tests/` (root cross-system) + all four sub-directories

Every created directory contains a README documenting its purpose, status, and owner phase.

### Directories Still Reserved

All directories above are **Reserved** or **Test Boundary Reserved**. No source code exists in any of them.

### ForgeMind Remains at Root

ForgeMind Studio source remains at the repository root. `legacy/forgemind/` is a placeholder only.

### Workspace Configuration Not Yet Added

No `pnpm-workspace.yaml`, root `package.json`, TypeScript project references, or Python workspace configurations have been added. These are Phase 2 Step 8 work.

### Source Packages Not Yet Created

No TypeScript packages, Python packages, or React components exist. Reserved boundaries only.

### Next Engineering Step

Phase 2 Step 8: Coding Standards and Architecture Conventions
