# Job Queue and Worker Policy

## Queue Type

`asyncio.Queue(maxsize=100)` — FIFO, in-process, no persistence.

## Queue Capacity

Maximum 100 queued items. `queue.full()` check before enqueue → 429 `job_queue_full`.

## FIFO Ordering

Jobs dispatched in submission order. No priority. No scheduling.

## Worker Count

Exactly 2 workers. Fixed at startup. Created as `asyncio.Task`.

## Concurrency

At most 2 jobs run simultaneously. Remaining jobs stay queued.

## Worker Lifecycle

Start: `asyncio.create_task` during FastAPI lifespan startup.
Stop: `task.cancel()` during lifespan shutdown. `asyncio.gather(*tasks, return_exceptions=True)`.

## Handler Failure

Worker catches all exceptions. Job marked `failed`. Worker continues with next queued job.

## Timeout

`asyncio.wait_for(handler(params), timeout=task_def.timeout_seconds)` — cancels coroutine, marks `timed-out`. Worker continues.

## Result Limits

`json.dumps(result)` → UTF-8 bytes. > 262_144 → job marked `failed` with `job_result_too_large`. Worker continues.

## Queue Full

HTTP 429 with `job_queue_full`. Job never created.

## Shutdown

`begin_shutdown()` → reject new submissions. `drain_queued_jobs()` → mark queued jobs `failed: service_shutting_down`. `worker_pool.stop()` → cancel workers → gather. Grace period: 5 seconds.

## Memory Boundaries

No disk spooling. No queue recovery after restart.

## Future Scaling

Multiple workers or priority queues require separate architecture review. Not added without approval.
