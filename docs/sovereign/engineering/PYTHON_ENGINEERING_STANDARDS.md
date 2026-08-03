# Python Engineering Standards

> **Status:** Defined — Phase 2 Step 8
> **Applies to:** All Sovereign AI Studio Python code including `services/sovereign-backend/`
> **Does NOT modify:** ForgeMind Studio source (`src/`, `main.py`, `tests/`)

---

## 1. Supported Python Version Policy

- A single minimum Python version will be declared in `pyproject.toml` when the backend
  package is created (Phase 4).
- CI and local development must use the declared approved version.
- Unsupported syntax (e.g., match statements below Python 3.10, walrus operator below 3.8)
  must not be introduced unless the minimum version supports it.
- The approved Python version for ForgeMind Studio is Python ≥ 3.10 (from existing `pyproject.toml`).
  New Sovereign code targets the same minimum unless a later decision changes it.

---

## 2. Type Hints

Type hints are **required** for:
- All public functions and methods
- All dataclasses
- All Protocol definitions
- All API request/response schemas
- All repository interfaces
- All model adapter interfaces
- All tool interfaces
- Return types on all non-trivial functions

**Allowed use of `Any`:** Only with a comment explaining why the type cannot be narrowed.

```python
# Good
def load_model(model_id: str, device: str) -> ModelRuntimeAdapter: ...

# Forbidden without justification
def load_model(model_id, device):  # missing type hints
```

**Avoid:**
- `Any` without explanation
- Overly broad `Union[X, Y, Z, ...]` that could be a Protocol
- `Optional[X]` when `X | None` is clearer (Python ≥ 3.10)

---

## 3. Dataclasses and Validation Models

**Use `@dataclass` for:**
- Internal, immutable or simple domain value objects
- Result types from internal operations
- Structured event payloads

**Use Pydantic-compatible validation for:**
- External API boundaries (request/response)
- User-supplied input that arrives over HTTP or IPC
- Plugin manifests
- Configuration loaded from disk

**Do not use** validation frameworks inside every internal domain object. Validation at
the boundary, plain typed dataclasses inside.

```python
# Good — dataclass for internal domain object
@dataclass(frozen=True)
class CheckpointMetadata:
    checkpoint_version: int
    iteration: int
    tokens_seen: int
    created_at: str

# Good — Pydantic for API boundary
class GenerationRequest(BaseModel):
    prompt: str
    max_new_tokens: int = Field(gt=0, le=4096)
    temperature: float = Field(gt=0.0, le=2.0)
```

---

## 4. Exception Handling

**Use structured, typed exception classes:**

```python
class SovereignError(Exception):
    """Base exception for all Sovereign AI Studio errors."""

class ModelLoadError(SovereignError):
    """Model could not be loaded from the given path."""

class CheckpointLoadError(SovereignError):
    """Checkpoint payload is missing required fields or incompatible."""
```

**Forbidden:**
```python
except:          # bare except — catches KeyboardInterrupt, SystemExit
pass             # swallowing an exception silently
except Exception:
    pass         # also forbidden — must at least log or re-raise
```

**Required pattern for infrastructure-to-domain translation:**

```python
try:
    raw = torch.load(path, weights_only=True)
except Exception as exc:
    raise CheckpointLoadError(
        f"Failed to load checkpoint from '{path}': {exc}"
    ) from exc
```

---

## 5. Context Managers

Use context managers for resource lifecycle:

```python
# Files
with open(path, encoding="utf-8") as f:
    content = f.read()

# Database transactions
async with db.transaction():
    await db.execute(...)

# Model lifecycle (planned)
with model_runtime.loaded(model_id) as model:
    output = model.generate(prompt)
```

**Required for:**
- File operations
- Database transactions
- Locks and semaphores
- Temporary directories
- Model loading/unloading
- Device resource management

---

## 6. Async Code

Async code must:
- **Not block the event loop** — use `asyncio.to_thread()` for CPU-bound or blocking I/O
- **Use cancellation correctly** — check `asyncio.CancelledError` and re-raise it
- **Define timeouts** — use `asyncio.wait_for()` for all external calls
- **Handle task cleanup** — cancel spawned tasks in `finally` blocks
- **Propagate structured errors** — not silently swallow exceptions in coroutines
- **Avoid orphan tasks** — every `asyncio.create_task()` must be awaited or cancelled

```python
# Good — timeout on external call
async def call_provider(request: ProviderRequest) -> ProviderResponse:
    try:
        return await asyncio.wait_for(
            _send_request(request),
            timeout=request.timeout_seconds,
        )
    except asyncio.TimeoutError:
        raise ProviderTimeoutError(f"Provider call exceeded {request.timeout_seconds}s")
```

---

## 7. File Operations

```python
from pathlib import Path

# Good
config_path = Path(config_dir) / "model_config.json"
config_path.read_text(encoding="utf-8")

# Forbidden
config_path = config_dir + "/" + "model_config.json"  # string concatenation
open(config_dir + "/" + filename)                       # unsanitized path join
```

**Rules:**
- Always use `pathlib.Path`, never string concatenation for paths
- Validate that paths are within expected boundaries (workspace scope)
- Never resolve symlinks outside approved workspace roots
- Use atomic writes for important files (write to temp, then rename)
- Validate that file extensions match expected types before processing

**Path traversal prevention:**
```python
def safe_workspace_path(base: Path, user_input: str) -> Path:
    resolved = (base / user_input).resolve()
    if not str(resolved).startswith(str(base.resolve())):
        raise PermissionError(f"Path '{user_input}' escapes workspace boundary")
    return resolved
```

---

## 8. Subprocesses

```python
# Good — argument array, no shell
result = subprocess.run(
    ["git", "status", "--short"],
    cwd=workspace_path,
    capture_output=True,
    text=True,
    timeout=30,
)

# Forbidden
subprocess.run(f"git status {user_input}", shell=True)  # injection risk
os.system(command)                                        # no output capture
```

**Rules:**
- Use argument arrays, never `shell=True` by default
- If `shell=True` is required, justify it, sanitize all inputs, and document the reason
- Always set `timeout`
- Always restrict `cwd` to the approved workspace
- Capture output — do not let subprocess inherit stdout unexpectedly
- Kill entire process trees on cancellation, not just the parent process

---

## 9. PyTorch and Model Code

**Required practices:**
- Explicit device handling — never assume CUDA is available
- Explicit dtype specification — never rely on defaults
- Determinism options documented — seed and deterministic mode choices explained
- `weights_only=True` for all `torch.load()` calls (addresses ARCH-RISK-011)
- Resource cleanup — `del model`, `torch.cuda.empty_cache()` when appropriate
- No hidden model downloads — downloads are explicit, user-approved, and audited
- No implicit global model state — models are passed explicitly, not stored in module globals
- Clear `model.train()` vs `model.eval()` mode management

```python
# Required checkpoint loading pattern
payload = torch.load(
    checkpoint_path,
    map_location="cpu",
    weights_only=True,  # REQUIRED — prevents arbitrary code execution
)

# Required device handling
device = get_default_device_name()  # never assume CUDA
model = LocalForgeSLM(config).to(device)
```

**Test guidance:**
- Use tiny models (minimal vocab, 1 layer, small embedding) for unit tests
- Use mock adapters for tests that do not need real models
- Never use production checkpoints in automated tests

---

## 10. Python Documentation

**Module docstring (required for all public modules):**
```python
"""
sovereign.core.planner
======================
Task planning service that converts an IntentResult into a structured
TaskPlan with approval markers, step dependencies, and rollback requirements.

No external network calls are made in this module.
Security note: Plans contain tool permission requests — validate before execution.
"""
```

**Function docstring (required for all public functions):**
```python
def plan_task(intent: IntentResult) -> TaskPlan:
    """Convert a classified intent into a structured execution plan.

    Args:
        intent: Classified intent with agent candidates and risk level.

    Returns:
        TaskPlan: Structured plan with ordered steps, approval markers,
                  expected outputs, and rollback requirements per step.

    Raises:
        PlanningError: If no valid execution path can be constructed.

    Side effects:
        None. Pure transformation — no I/O, no state mutation.
    """
```

**When to add inline comments:**
- Explain *why*, not what the code does
- Document non-obvious constraints or security requirements
- Document backward-compatibility decisions
- Document known limitations

```python
# weights_only=True is required to prevent arbitrary code execution via
# pickle deserialization in untrusted checkpoint files (ARCH-RISK-011)
payload = torch.load(path, map_location="cpu", weights_only=True)
```
