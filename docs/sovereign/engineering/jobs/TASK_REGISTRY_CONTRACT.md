# Task Registry Contract

## Static Registration

Tasks are registered at module load in `catalog.py`. No dynamic imports. No filesystem scanning.

## Task Identifier Format

`namespace.task-name` — e.g., `diagnostics.backend-self-check`

## Versioning

`task_version: "1.0"` — string field, no semver parsing.

## Parameter Models

Empty dict `{}` for Step 22. Strict Pydantic-style rejection of unknown fields.

## Result Models

Dict with string keys. Size-limited to 256 KiB.

## Timeouts

Per-task integer seconds. Default 10s for diagnostic. Max 300s globally.

## Handler Contract

Async coroutine `async def handler(parameters: dict) -> dict`. No side effects required.

## Catalog Sanitization

`get_catalog()` excludes: handler reference, Python module name, import path, callable repr.

## Duplicate Rejection

Same `(task_type, task_version)` pair raises `ValueError` at registration time.

## Test-Only Tasks

Registered only in test fixtures. Never appear in production catalog. Never bundled into renderer.

## Forbidden Dynamic Loading

No `importlib.import_module`, `__import__`, eval, exec, or entry-point discovery.

## Future Extension Rules

New tasks require: static registration in `catalog.py`, strict parameter model, strict result model, security review.
