# Sovereign AI Studio — Local Job System Engineering

## Documents

| Document | Purpose |
|---|---|
| [LOCAL_JOB_SYSTEM_ARCHITECTURE.md](LOCAL_JOB_SYSTEM_ARCHITECTURE.md) | Full architecture with flow diagram |
| [TASK_REGISTRY_CONTRACT.md](TASK_REGISTRY_CONTRACT.md) | Static task registration contract |
| [JOB_STATE_AND_RESULT_CONTRACT.md](JOB_STATE_AND_RESULT_CONTRACT.md) | Job states, transitions, and revisions |
| [JOB_QUEUE_AND_WORKER_POLICY.md](JOB_QUEUE_AND_WORKER_POLICY.md) | Queue and worker pool policies |
| [JOB_API_AND_IPC_CONTRACT.md](JOB_API_AND_IPC_CONTRACT.md) | Backend endpoints and IPC channels |
| [JOB_SECURITY_BOUNDARY.md](JOB_SECURITY_BOUNDARY.md) | Security threat model and restrictions |
| [JOB_TEST_BASELINE.md](JOB_TEST_BASELINE.md) | Test strategy and coverage |
| [LOCAL_JOB_SYSTEM_MANIFEST.json](LOCAL_JOB_SYSTEM_MANIFEST.json) | Machine-readable job system status |

## Current Status

**Phase 4 Step 22** — Local job and task execution system implemented.

One production task: `diagnostics.backend-self-check`.
Activity route is functional. Job history is memory-only.
Streaming, progress, and cancellation belong to Step 23.
