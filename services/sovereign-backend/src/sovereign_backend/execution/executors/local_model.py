"""
Local model executor for Step 49.
Delegates to an injected local runtime runner or returns a bounded local-runtime error
when no local runtime adapter is active.
"""
from __future__ import annotations

import time
from typing import Any, Awaitable, Callable

from sovereign_backend.execution.models import ExecutorResult


LocalRunnerFn = Callable[..., Awaitable[str]]


class LocalModelExecutor:
    def __init__(self, runner: LocalRunnerFn | None = None) -> None:
        self._runner = runner

    async def execute(
        self,
        *,
        target_id: str,
        model_id: str | None,
        system_instruction: str,
        user_prompt: str,
        bound_inputs: dict[str, Any],
    ) -> ExecutorResult:
        started = time.monotonic()
        if self._runner is None:
            return ExecutorResult(
                ok=False,
                failure_category="transient-runtime",
                error_code="local_runtime_unavailable",
                error_message="No active local model runtime is available for this profile.",
                duration_ms=int((time.monotonic() - started) * 1000),
                model_id=model_id,
            )
        try:
            text = await self._runner(
                target_id=target_id,
                model_id=model_id,
                system_instruction=system_instruction,
                user_prompt=user_prompt,
                bound_inputs=bound_inputs,
            )
            return ExecutorResult(
                ok=True,
                output_text=str(text),
                content_type="text/plain",
                duration_ms=int((time.monotonic() - started) * 1000),
                model_id=model_id,
            )
        except TimeoutError as exc:
            return ExecutorResult(
                ok=False,
                failure_category="timeout",
                error_code="local_runtime_timeout",
                error_message=str(exc) or "Local model execution timed out.",
                duration_ms=int((time.monotonic() - started) * 1000),
                model_id=model_id,
            )
        except RuntimeError as exc:
            return ExecutorResult(
                ok=False,
                failure_category="transient-runtime",
                error_code="local_runtime_error",
                error_message=str(exc) or "Local model execution failed.",
                duration_ms=int((time.monotonic() - started) * 1000),
                model_id=model_id,
            )
        except ValueError as exc:
            return ExecutorResult(
                ok=False,
                failure_category="validation-error",
                error_code="local_validation_error",
                error_message=str(exc) or "Local model input validation failed.",
                duration_ms=int((time.monotonic() - started) * 1000),
                model_id=model_id,
            )
