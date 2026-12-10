# Streaming Generation Test Baseline

**Phase 6, Step 36**

## 1. Backend Tests (`services/sovereign-backend/tests/`)

- `test_migration_v11.py` — Migration v11 schema & non-text metadata table
- `test_generation_streaming_events.py` — States, transitions, delta sanitization, coalescing, retention, replay, snapshot/stream-reset
- `test_generation_streaming_coordinator.py` — Fake-adapter streaming, completed persistence, queued/active cancellation, no partial persistence, no prompt/delta/response logging
- `test_generation_streaming_endpoints.py` — Authenticated SSE, snapshot, generate-stream, cancel endpoints
- `test_step_36_backend_contract.py` — Step 36 files, migration v11, health components, no network

## 2. Desktop Tests (`apps/desktop/tests/`)

- `generation-contracts.test.ts` — Shared contracts, limits, 4 IPC channels
- `generation-parser.test.ts` — Bounded SSE parser, split chunks, oversized rejection, event ordering & coalescing store
- `generation-ui.test.tsx` — Reducer, `StreamedResponse`, `StopGenerationControl`, `Not saved` badge, backend restart interruption
- `step-36-desktop-contract.test.ts` — IPC registration, preload surface, no direct renderer SSE
