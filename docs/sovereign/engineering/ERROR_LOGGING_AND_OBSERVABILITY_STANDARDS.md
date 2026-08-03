# Error Handling, Logging, and Observability Standards

> **Status:** Defined — Phase 2 Step 8

---

## 1. Error Categories

Every error must belong to one of these categories:

| Category | Description |
|---|---|
| `validation` | Invalid input, malformed request, constraint violation |
| `configuration` | Missing or invalid config file, schema mismatch |
| `permission` | Insufficient permission to perform the action |
| `authentication` | Invalid session token, missing credentials |
| `privacy` | Blocked by privacy policy or local-only mode |
| `network` | Connection failure, DNS failure, SSL error |
| `provider` | External LLM API error, rate limit, timeout |
| `model` | Model load failure, shape mismatch, OOM |
| `tool` | Tool execution failure, timeout, scope violation |
| `storage` | Database error, disk full, artifact not found |
| `database` | Schema migration failure, constraint violation |
| `resource` | CPU/GPU exhaustion, memory pressure |
| `cancellation` | User-initiated cancellation of operation |
| `compatibility` | Tokenizer mismatch, checkpoint version incompatible |
| `internal` | Unexpected internal error (bug) |

---

## 2. Error Rules

**Errors must have stable codes:**
```python
class ErrorCode:
    VALIDATION_INVALID_INPUT = "VALIDATION_INVALID_INPUT"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    MODEL_LOAD_FAILED = "MODEL_LOAD_FAILED"
    CHECKPOINT_INCOMPATIBLE = "CHECKPOINT_INCOMPATIBLE"
    PRIVACY_LOCAL_ONLY_MODE = "PRIVACY_LOCAL_ONLY_MODE"
    # ... stable, documented codes
```

**Errors must have user-safe messages:**
```python
# Good — user-safe message
raise ModelLoadError(
    code=ErrorCode.MODEL_LOAD_FAILED,
    message=f"Could not load model '{model_id}'. "
            "Check that the model file exists and is a supported format.",
    category="model",
    retryable=False,
)

# Forbidden — exposes internal path
raise Exception(f"Failed to open /Users/username/.sovereign/models/model.gguf: [Errno 2]")
```

**Preserve technical detail for local diagnostics:**
```python
try:
    payload = torch.load(path, weights_only=True)
except Exception as exc:
    logger.debug("Checkpoint load failure detail", exc_info=True)  # full detail in logs
    raise CheckpointLoadError(
        message="Checkpoint could not be loaded. Run diagnostics for details.",
        category="compatibility",
        retryable=False,
    ) from exc  # chain for traceback in debug mode
```

---

## 3. Cancellation

Cancellation is **not** an error. It is a separate result category.

```python
class CancellationResult:
    """Represents a successfully cancelled operation."""
    job_id: str
    cancelled_at: str
    partial_results_preserved: bool
    rollback_performed: bool
```

Cancellation must:
- Be represented separately from errors in result types
- Be idempotent (cancelling an already-cancelled job is a no-op, not an error)
- Signal workers to stop cleanly
- Preserve already-approved partial results
- Clean up temporary resources
- Record the final cancelled state in the job history

---

## 4. Logging Rules

**Always use structured logging (JSON-compatible):**

```python
import logging
import json

logger = logging.getLogger("sovereign.core.executor")

# Good — structured
logger.info(
    "Job execution started",
    extra={
        "event": "job.started",
        "job_id": job.job_id,
        "agent_id": job.agent_id,
        "workspace_id": job.workspace_id,
        "duration_ms": None,
    }
)

# Forbidden — unstructured
logger.info(f"Job {job_id} started for agent {agent_id}")
```

**Required log fields:**

| Field | Description |
|---|---|
| `timestamp` | ISO 8601 UTC |
| `severity` | DEBUG / INFO / WARNING / ERROR / CRITICAL |
| `component` | `sovereign.core.executor`, `sovereign.models.adapter`, etc. |
| `event` | Stable event name: `job.started`, `model.loaded`, `tool.executed` |
| `request_id` | Correlation ID for the originating request |
| `job_id` | Associated job (if applicable) |
| `result` | `success`, `failure`, `cancelled` |
| `duration_ms` | Wall-clock time for completed operations |

---

## 5. What Must Never Be Logged

```python
# FORBIDDEN in all logs
logger.info(f"Using API key: {api_key}")           # secrets
logger.debug(f"User prompt: {full_prompt_text}")   # private user content
logger.info(f"Checkpoint data: {checkpoint_dict}") # model weights
logger.error(f"Session token: {session_token}")    # authentication token
logger.debug(f"Password: {password}")              # credentials
```

**Rule:** If a value could be a secret, credential, token, or private user content,
it must never appear in logs. Use redaction markers:
```python
logger.debug("Provider configured", extra={"provider": "openai", "key_present": bool(api_key)})
```

---

## 6. Observability Architecture

**All observability is local by default.** No external analytics, no silent telemetry.

**Log storage:** Local filesystem in platform-appropriate log directory.
Log files are user-accessible and can be included in diagnostic exports.

**Metrics (planned):** Local in-memory metrics exposed through the backend health endpoint.
No external metrics service by default.

**Diagnostic export:** User-initiated export of local logs and metrics. Export redacts
secrets and sensitive content before writing to user-specified path.

**Prohibited:**
```python
# Forbidden — silent external analytics
import posthog
posthog.capture("user_query", properties={...})

# Forbidden — calling external logging service
requests.post("https://analytics.example.com/events", json={...})
```

---

## 7. Log Severity Guidelines

| Severity | When to use |
|---|---|
| `DEBUG` | Detailed diagnostic information for developer troubleshooting |
| `INFO` | Normal significant events (job started, model loaded, user action) |
| `WARNING` | Something unexpected but recoverable (retrying, degrading gracefully) |
| `ERROR` | Operation failed, user-visible impact, recovery attempted |
| `CRITICAL` | System-level failure, data integrity risk, security event |

Default log level in production: `INFO`
Default log level in development: `DEBUG`
