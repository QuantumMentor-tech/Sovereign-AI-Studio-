"""
Production task: models.generate-once — Step 33.
One-shot bounded inference through the job system.
Never persists prompt or output. Cooperative cancellation. Timeout enforced.
"""
from __future__ import annotations
import logging
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from sovereign_backend.jobs.execution_context import ExecutionContext

logger = logging.getLogger(__name__)


async def generate_once(
    parameters: dict[str, Any],
    ctx: "ExecutionContext | None" = None,
) -> dict[str, Any]:
    """
    Execute one bounded local inference.

    Parameters (validated, not from renderer directly):
      model_id: str
      adapter_id: str
      prompt: str           — NOT logged, NOT persisted
      maximum_new_tokens: int
      temperature: float
      seed: int | None
      db_path: str          — backend internal
      coordinator_key: str  — backend internal to locate coordinator

    Returns safe result (no prompt echo, no raw command, no paths).
    """
    model_id = parameters.get("model_id", "")
    adapter_id = parameters.get("adapter_id", "")
    prompt = parameters.get("prompt", "")
    maximum_new_tokens = int(parameters.get("maximum_new_tokens", 32))
    temperature = float(parameters.get("temperature", 0.7))
    seed = parameters.get("seed")

    if not model_id or not adapter_id or not prompt:
        return {"status": "failed", "error": "Missing required parameters"}

    if ctx and ctx.is_cancellation_requested():
        return {"status": "cancelled"}

    if ctx:
        ctx.report_progress(
            stage="preparing",
            message="Preparing runtime…",
            completed=0, total=3, percentage=0,
        )

    from sovereign_backend.runtime.limits import (
        MAX_PROMPT_CHARS, MAX_NEW_TOKENS, MIN_TEMPERATURE, MAX_TEMPERATURE,
    )

    # Validate limits (double-check regardless of caller)
    prompt_clean = prompt[:MAX_PROMPT_CHARS]
    max_tokens = max(1, min(maximum_new_tokens, MAX_NEW_TOKENS))
    temp = max(MIN_TEMPERATURE, min(temperature, MAX_TEMPERATURE))

    from sovereign_backend.runtime.models import GenerateOnceRequest

    request = GenerateOnceRequest(
        model_id=model_id,
        prompt=prompt_clean,
        maximum_new_tokens=max_tokens,
        temperature=temp,
        seed=int(seed) if seed is not None else None,
    )

    if ctx:
        ctx.report_progress(
            stage="generating",
            message="Executing inference…",
            completed=1, total=3, percentage=33,
        )

    if ctx and ctx.is_cancellation_requested():
        return {"status": "cancelled"}

    # Get coordinator from app state via job parameters
    coordinator_ref = parameters.get("_coordinator_ref")
    if coordinator_ref is None:
        return {"status": "failed", "error": "Runtime coordinator not available"}

    try:
        result = coordinator_ref.generate_once_sync(
            job_id=parameters.get("job_id", "unknown"),
            request=request,
            adapter_id=adapter_id,
            ctx=ctx,
        )
    except Exception as exc:
        logger.error(
            '{"event": "generation_task_error", "error_type": "%s"}',
            type(exc).__name__,
        )
        return {
            "status": "failed",
            "error_type": type(exc).__name__,
            "model_id": model_id,
            "adapter_id": adapter_id,
        }

    if ctx:
        ctx.report_progress(
            stage="completed",
            message="Generation complete.",
            completed=3, total=3, percentage=100,
        )

    # Return safe result (no prompt echo)
    return {
        "status": "completed" if result.finish_reason == "completed" else result.finish_reason,
        "model_id": result.model_id,
        "adapter_id": result.adapter_id,
        "text": result.text,
        "finish_reason": result.finish_reason,
        "generated_token_count": result.generated_token_count,
        "duration_ms": result.duration_ms,
        "runtime_warnings": result.runtime_warnings,
    }
