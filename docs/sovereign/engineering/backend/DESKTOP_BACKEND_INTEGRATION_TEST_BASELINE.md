# Desktop Backend Integration Test Baseline — Sovereign AI Studio

## Test Strategy

Step 20 adds 17 new test files covering lifecycle, IPC, preload, renderer, and security.

## Unit Tests (with fake dependencies)

- `backend-token.test.ts` — token generation, length, charset, uniqueness
- `backend-environment.test.ts` — sanitization, proxy removal, token injection
- `backend-command-resolver.test.ts` — repo resolution, fixed args, unavailable mode
- `backend-startup-parser.test.ts` — chunks, CRLF, malformed, timeout, cancellation
- `backend-status-store.test.ts` — transitions, duplicate suppression, immutability
- `backend-lifecycle-manager.test.ts` — start, fail, restart, stop, health, events
- `backend-restart.test.ts` — restart sequence, cooldown, status flow
- `backend-shutdown.test.ts` — stop, already-stopped, quit protection

## Contract Tests (source scanning)

- `backend-client.test.ts` — fixed host, timeout, auth, no fetch
- `backend-ipc.test.ts` — channels, sender validation, no generic proxy
- `preload-backend-bridge.test.ts` — approved methods only, no generic IPC
- `renderer-backend-boundary.test.ts` — no fetch, no XMLHttpRequest, no Authorization

## Renderer Tests

- `backend-renderer-context.test.tsx` — initial status, provider requirement
- `backend-ui-integration.test.tsx` — status display, restart button, no secrets

## Security Tests

- `backend-secret-leak.test.ts` — token not in IPC, preload, contracts, renderer

## Completion Contract

- `step-20-completion-contract.test.ts` — all files exist, IPC count, lockfiles unchanged

## Real Process Integration Tests

- `backend-process-integration.test.ts` — requires `RUN_BACKEND_INTEGRATION=true`
  - Real spawn, real descriptor, real readiness, real metadata, real stop
  - No orphan process, no token leakage

## Commands

```bash
# Regular desktop tests (all tests except real-process integration)
pnpm test:desktop

# Real backend integration tests
RUN_BACKEND_INTEGRATION=true pnpm test:desktop:backend-integration

# Backend Python tests
pnpm backend:test
```

## Test Environment

- No real tokens committed
- No real secrets
- Fake deps via dependency injection
- Integration tests use loopback only
- Environment isolated per test session

## Known Limitations

- Real integration tests require uv in PATH
- Fake deps don't exercise OS process management
- Cross-platform process termination not fully tested

## Step 21 Handoff

- SQLite tests
- Persistent preferences tests
- Workspace persistence tests
