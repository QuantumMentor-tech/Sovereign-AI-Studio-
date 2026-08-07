# Job Streaming Test Baseline

**Step 23**

## Backend Tests (419 total)

### New Step 23 test files

| File | Coverage |
|------|----------|
| `test_event_models.py` | EventType, ProgressPayload validation, JobEventEnvelope |
| `test_event_broker.py` | Publish, subscribe, unsubscribe, replay, session tracking |
| `test_event_history.py` | Bounded history (maxlen=1000), eviction |
| `test_event_backpressure.py` | Slow subscriber removal, queue full handling |
| `test_job_event_replay.py` | Last-Event-ID replay, gap detection |
| `test_job_event_reset.py` | Session change triggers stream.reset |
| `test_job_event_stream.py` | SSE endpoint auth, content-type, heartbeat |
| `test_job_progress.py` | ProgressReporter sequence, truncation, percentage derivation |
| `test_job_cancellation.py` | State transitions: cancelled, cancelling |
| `test_job_queued_cancellation.py` | Direct cancel of queued job, idempotency |
| `test_job_cancellation_races.py` | Double cancel, cancel after terminal |
| `test_job_cancellation_shutdown.py` | Cancel during shutdown grace period |
| `test_job_running_cancellation.py` | Cooperative cancellation via CancellationHandle |
| `test_step_23_backend_contract.py` | ACTIVE_STATES, TERMINAL_STATES, endpoint registration |

## Desktop Tests (1177 total)

### New Step 23 test files

| File | Coverage |
|------|----------|
| `task-contracts-step23.test.ts` | New states, CANCELLABLE_JOB_STATES, progress field |
| `job-event-parser.test.ts` | SseLineParser chunk handling, oversized lines, heartbeat |
| `job-event-store.test.ts` | lastEventId tracking, session tracking, reset |
| `backend-job-event-stream.test.ts` | Stream construction, dispose, EventEmitter interface |
| `job-event-reducer.test.ts` | STREAM_RESET, APPLY_LIST, APPLY_SNAPSHOT, APPLY_EVENT |
| `job-event-context.test.tsx` | Provider rendering, subscription, throws outside provider |
| `job-cancel-ipc.test.ts` | Channel constants, isValidJobIdForCancel, validateJobEvent |
| `preload-step23-bridge.test.ts` | cancel and onEvent on window.sovereign.jobs |
| `activity-page-step23.test.tsx` | ActivityPage renders, SSE notice, section structure |
| `activity-progress.test.tsx` | JobProgress with/without percentage, stage/message |
| `activity-cancel.test.tsx` | Cancel button states, onCancelled callback, error display |
| `renderer-boundary-step23.test.ts` | No Electron imports in renderer, no token exposure |
| `job-secret-leak-step23.test.ts` | Token not in URL, no fetch in renderer, Bearer auth only |
| `step-23-desktop-contract.test.ts` | File existence, preload methods, no 1s polling |
| `job-real-backend-integration-step23.test.ts` | Skipped (real backend only) |

## Known Skipped Tests

4 real-backend integration tests are always skipped in unit test runs. They require `SOVEREIGN_BACKEND_PORT` and `SOVEREIGN_BACKEND_TOKEN` environment variables.
