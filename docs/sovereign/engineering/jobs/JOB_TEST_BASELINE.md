# Job Test Baseline — Sovereign AI Studio

## Backend Tests (343 total including Step 19 suite)

| File | Coverage |
|---|---|
| test_task_registry.py | Registry, catalog, duplicates, disabled tasks |
| test_task_catalog_endpoint.py | Auth, fields, no handler exposure |
| test_job_models.py | States, transitions, revisions, public snapshot |
| test_job_store.py | Add, get, idempotency, list, eviction |
| test_job_manager.py | Submit, execute, timeout, failure, result limits |
| test_job_worker_pool.py | End-to-end, failure survival, max concurrency=2 |
| test_job_submission_endpoint.py | Auth, valid, unknown task, invalid UUID, extra fields |
| test_job_detail_endpoint.py | Auth, existing, missing, invalid UUID |
| test_job_list_endpoint.py | Auth, empty, after submission, limits, state filter |
| test_job_idempotency.py | Same ID same job, conflict |
| test_job_queue_capacity.py | 429 when full |
| test_job_timeout.py | Timed-out state, no traceback, worker survives |
| test_job_result_limits.py | job_result_too_large, parameter size |
| test_job_shutdown.py | Reject new, drain queued, service_shutting_down |
| test_job_security.py | No handler, no traceback, no sensitive fields |
| test_job_no_external_network.py | Source scan, no external URLs |
| test_step_22_backend_contract.py | Production count, stable codes, endpoint auth |

## Desktop Tests (1031 total)

| File | Coverage |
|---|---|
| task-contracts.test.ts | Types, isJobSnapshot |
| task-payload-validation.test.ts | Request, UUID, list query |
| backend-job-client.test.ts | Source contracts, fixed host, auth |
| preload-job-bridge.test.ts | 4 methods, correct channels, no token |
| renderer-job-boundary.test.ts | No fetch, no Authorization, no node:http |
| job-secret-leak.test.ts | No token in IPC, contracts, activity |
| step-22-desktop-contract.test.ts | Files exist, channels, activity available |
| activity-page.test.tsx | Heading, no cancel, no progress |
| job-real-backend-integration.test.ts | Skipped unless RUN_BACKEND_INTEGRATION=true |

## Commands

```bash
# Backend tests
uv run --project services/sovereign-backend pytest -p no:cacheprovider --asyncio-mode=auto services/sovereign-backend/tests

# Desktop tests
pnpm test:desktop

# Real backend integration
RUN_BACKEND_INTEGRATION=true pnpm test:desktop
```

## Platform Coverage

Verified: win32-x64. macOS and Linux pending.

## Known Limitations

1. Real concurrency tests depend on asyncio timing
2. Worker shutdown tests use cancellation
3. Integration tests require uv in PATH
