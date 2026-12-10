# Session Test Baseline

**Phase 6, Step 35**

## 1. Backend Tests (`services/sovereign-backend/tests/`)

- `test_migration_v10.py` — Migration v10 tables, indexes, and constraints
- `test_prompt_templates.py` — Validation, revisions, archive/restore, ownership
- `test_generation_presets.py` — Parameter bounds, adapter compatibility, revisions
- `test_context_planning.py` — Token estimation precedence/confidence, strategies, deterministic budgeting, overflow
- `test_session_generation.py` — One-shot generation, user/assistant persistence, failure/cancellation without partial persistence, no prompt logging, restart persistence
- `test_session_endpoints.py` — All 22 authenticated endpoints
- `test_step_35_backend_contract.py` — Step 35 module, migration v10, task registry, health, and boundary contract

## 2. Desktop Tests (`apps/desktop/tests/`)

- `session-contracts.test.ts` — Shared contracts, limits, and 22 IPC channels
- `session-validation.test.ts` — Main-process payload validation
- `session-panels.test.tsx` — `LocalSessionsPanel`, `SessionList`, `SessionEditor`, `SessionMessageList`, `ContextPreviewPanel`, `SessionComposer`, `PromptTemplateManager`, `GenerationPresetManager`, `LocalPersistenceNotice`, draft preservation, accessibility
- `step-35-desktop-contract.test.ts` — IPC registration, preload surface, 9-route preservation, client security
