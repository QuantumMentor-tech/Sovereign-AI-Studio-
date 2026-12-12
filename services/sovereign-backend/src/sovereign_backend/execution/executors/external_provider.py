"""
External provider executor for Step 49.
Respects Emergency Stop / provider security policy and delegates through an injected
provider runner (never bypassing Step 38-43 gateway & security boundaries).
"""
from __future__ import annotations

import time
from typing import Any, Awaitable, Callable

from sovereign_backend.execution.models import ExecutorResult


ExternalRunnerFn = Callable[..., Awaitable[str]]


class ExternalProviderExecutor:
    def __init__(
        self,
        *,
        provider_security: Any = None,
        runner: ExternalRunnerFn | None = None,
    ) -> None:
        self._provider_security = provider_security
        self._runner = runner

    async def execute(
        self,
        *,
        target_id: str,
        provider_id: str | None,
        model_id: str | None,
        system_instruction: str,
        user_prompt: str,
        bound_inputs: dict[str, Any],
    ) -> ExecutorResult:
        started = time.monotonic()
        if self._provider_security is not None:
            emergency = getattr(self._provider_security, "emergency_stop_active", False)
            if callable(emergency):
                emergency = emergency()
            if emergency:
                return ExecutorResult(
                    ok=False,
                    failure_category="policy-denied",
                    error_code="emergency_stop_active",
                    error_message="External provider execution blocked by Emergency Stop.",
                    duration_ms=int((time.monotonic() - started) * 1000),
                    provider_id=provider_id,
                    model_id=model_id,
                )

        if self._runner is None:
            return ExecutorResult(
                ok=False,
                failure_category="transient-provider",
                error_code="external_provider_unavailable",
                error_message="No external provider gateway runner is configured.",
                duration_ms=int((time.monotonic() - started) * 1000),
                provider_id=provider_id,
                model_id=model_id,
            )

        try:
            text = await self._runner(
                target_id=target_id,
                provider_id=provider_id,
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
                provider_id=provider_id,
                model_id=model_id,
            )
        except TimeoutError as exc:
            return ExecutorResult(
                ok=False,
                failure_category="timeout",
                error_code="external_provider_timeout",
                error_message=str(exc) or "External provider execution timed out.",
                duration_ms=int((time.monotonic() - started) * 1000),
                provider_id=provider_id,
                model_id=model_id,
            )
        except RuntimeError as exc:
            return ExecutorResult(
                ok=False,
                failure_category="transient-provider",
                error_code="external_provider_error",
                error_message=str(exc) or "External provider call failed.",
                duration_ms=int((time.monotonic() - started) * 1000),
                provider_id=provider_id,
                model_id=model_id,
            )
        except ValueError as exc:
            return ExecutorResult(
                ok=False,
                failure_category="validation-error",
                error_code="external_validation_error",
                error_message=str(exc) or "External provider validation failed.",
                duration_ms=int((time.monotonic() - started) * 1000),
                provider_id=provider_id,
                model_id=model_id,
            )
