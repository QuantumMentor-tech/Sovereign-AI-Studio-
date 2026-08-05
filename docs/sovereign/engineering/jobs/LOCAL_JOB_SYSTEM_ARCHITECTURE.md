# Local Job System Architecture — Sovereign AI Studio

## Purpose

Bounded in-memory task execution for local diagnostic and utility operations.

## Flow Diagram

```
Activity Page
      ↓ Typed Preload Job API
      ↓ (no direct HTTP — renderer prohibited)
Electron Main Job Client
      ↓ Authenticated Fixed-Path HTTP
Python Backend API
      ↓ (4 new protected endpoints)
Job Manager
   ├── Job Store (200 records max, memory-only)
   ├── Bounded Queue (100 jobs, asyncio.Queue, FIFO)
   └── Two Workers
           ↓
   Static Task Registry
           ↓
   Handler (diagnostics.backend-self-check)
```

## Trust Boundary

Renderer → Preload (typed) → Electron Main (token owner) → Backend (authenticated)

## Static Task Registry

Immutable at startup. One production task in Step 22. No dynamic loading.

## Job Manager

One per FastAPI application. Owns registry, store, queue, workers. Never created per request.

## Job Store

OrderedDict keyed by job_id. Newest-first listing. Evicts oldest terminal jobs first. Active jobs never evicted.

## Queue

`asyncio.Queue(maxsize=100)`. FIFO. No persistence. Cleared on restart.

## Worker Pool

Two asyncio tasks started in lifespan startup. Each pulls from queue, executes handler with timeout, validates result size, transitions job state.

## Execution Flow

1. Submit: validate task, check idempotency, enqueue
2. Worker picks up: transition queued→running
3. Execute with `asyncio.wait_for(handler(), timeout)`
4. On success: check result size → transition running→succeeded
5. On timeout: transition running→timed-out
6. On error: transition running→failed
7. Worker continues regardless

## Timeout Handling

Per-task `asyncio.wait_for`. Worker catches `TimeoutError`. No traceback returned.

## Result Validation

`json.dumps(result).encode('utf-8')` measured. > 256 KiB → fail with `job_result_too_large`.

## Idempotency

`client_request_id` (UUID v4 from Electron main) → job_id mapping in store. Same task+params → return existing. Different → 409.

## Retention

200 records max. Terminal jobs evicted first (oldest). Active jobs never evicted.

## Backend API

- `GET /api/v1/tasks/catalog` — safe catalog
- `POST /api/v1/jobs` — submit (202/422/409/429)
- `GET /api/v1/jobs/{job_id}` — detail
- `GET /api/v1/jobs` — list (limit/state filter)

## Electron Main Client

`BackendJobClient` — fixed paths, Bearer auth from lifecycle manager client. No arbitrary URL.

## IPC

`tasks:get-catalog`, `jobs:submit`, `jobs:get`, `jobs:list`. Sender validated.

## Preload

`window.sovereign.tasks.getCatalog()`, `window.sovereign.jobs.{submit,get,list}()`.

## Activity UI

Functional page: catalog display, run diagnostic task, recent jobs, job detail, manual refresh, bounded polling (1s interval, 60s max).

## Polling

Starts when active jobs exist. Stops on terminal. Stops on unmount. No overlap. Bounded duration.

## Shutdown

`begin_shutdown()` → reject new jobs → drain queued → stop workers (with 5s grace).

## Security

No eval, exec, shell. Static handlers only. No renderer-defined handlers. No external network tasks. Token never in job data. Tracebacks never returned.

## Known Limitations

- Memory-only — restart clears all jobs
- No streaming (Step 23)
- No cancellation (Step 23)
- No persistence (future)
- One production task (Step 22)

## Step 23 Handoff

Step 23 adds streaming events, progress reporting, and task cancellation on top of this foundation.
