# Model Profile Test Baseline

**Phase 6, Step 34**

## 1. Backend Test Suites

Located in `services/sovereign-backend/tests/`:

- `test_migration_v9.py` — Migration v9 schema, tables, indexes, and constraints
- `test_quantization_detection.py` — Quantization normalization, confidence, and detection precedence
- `test_model_profiles_repository.py` — Families, variants, profiles, optimistic revisions, default-profile transaction, archive/restore
- `test_profile_recommendations.py` — Compatibility evaluation, conservative memory estimation, advisory recommendations, 24h TTL
- `test_model_profile_task.py` — `models.test-profile` execution, compatibility gating, cancellation, no prompt/output persistence
- `test_model_profile_endpoints.py` — All 19 authenticated `/api/v1/model-families*`, `/api/v1/models/*/variant`, and `/api/v1/model-profiles*` endpoints
- `test_step_34_backend_contract.py` — Step 34 module, migration v9, task registry, and boundary contract checks

## 2. Desktop Test Suites

Located in `apps/desktop/tests/`:

- `model-profile-contracts.test.ts` — Shared DTOs, hard limits, and IPC channel contracts
- `model-profile-validation.test.ts` — Main-process payload validation and rejection of forbidden fields (`executable_path`, `commandFlag`, etc.)
- `model-profile-panels.test.tsx` — `ModelQuantizationPanel` and `ModelProfilesPanel` rendering, accessibility, and interactions
- `step-34-desktop-contract.test.ts` — 19 IPC channels, `main.ts` registration, `preload.ts` surface, and client security checks
