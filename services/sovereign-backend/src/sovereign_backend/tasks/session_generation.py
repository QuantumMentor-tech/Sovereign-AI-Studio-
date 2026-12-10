"""
Production task: models.generate-session-response — Step 35.
Executes bounded one-shot local inference for an active generation session,
persists user message before inference and final assistant message on completion.
Never persists partial output. Never logs prompt or response content.
"""
from __future__ import annotations
import logging
from pathlib import Path
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from sovereign_backend.jobs.execution_context import ExecutionContext

logger = logging.getLogger(__name__)


async def generate_session_response(
    parameters: dict[str, Any],
    ctx: "ExecutionContext | None" = None,
) -> dict[str, Any]:
    """Run one-shot session response generation."""
    session_id = str(parameters.get("session_id", "")).strip()
    db_path_str = str(parameters.get("db_path", "")).strip()
    content = parameters.get("content", "")

    if not session_id or not db_path_str or not isinstance(content, str) or not content.strip():
        return {"status": "failed", "error": "Missing required session generation parameters"}

    if ctx and ctx.is_cancellation_requested():
        return {"status": "cancelled"}

    if ctx:
        ctx.report_progress(
            stage="validating-session",
            message="Validating session and model profile…",
            completed=0,
            total=4,
            percentage=0,
        )

    from sovereign_backend.sessions.generation_service import SessionGenerationService
    from sovereign_backend.sessions.models import SessionGenerateRequest

    req = SessionGenerateRequest(
        content=content,
        expected_revision=parameters.get("expected_revision"),
        generation_preset_id=parameters.get("generation_preset_id"),
        prompt_template_id=parameters.get("prompt_template_id"),
        context_strategy=parameters.get("context_strategy"),
        recent_message_count=parameters.get("recent_message_count"),
        selected_message_ids=parameters.get("selected_message_ids"),
    )

    coordinator = ctx.runtime_coordinator if ctx else None
    svc = SessionGenerationService(Path(db_path_str))
    try:
        result = svc.generate_response(
            session_id=session_id,
            req=req,
            coordinator=coordinator,
            ctx=ctx,
        )
    except ValueError as exc:
        return {"status": "failed", "session_id": session_id, "error": str(exc)}
    except RuntimeError as exc:
        if "cancelled" in str(exc).lower():
            return {"status": "cancelled", "session_id": session_id}
        return {"status": "failed", "session_id": session_id, "error": str(exc)}
    except Exception as exc:
        return {"status": "failed", "session_id": session_id, "error": type(exc).__name__}

    if ctx:
        ctx.report_progress(
            stage="completed",
            message="Local response saved.",
            completed=4,
            total=4,
            percentage=100,
        )

    return {
        "status": "completed",
        "session_id": session_id,
        "user_message_id": result.user_message.message_id,
        "assistant_message_id": result.assistant_message.message_id if result.assistant_message else None,
        "generation_run_id": result.generation_run.generation_run_id,
        "finish_reason": result.generation_run.finish_reason,
        "estimated_input_tokens": result.context_plan.estimated_input_tokens,
        "generated_token_count": result.generation_run.generated_token_count,
        "duration_ms": result.generation_run.duration_ms,
        "session_revision": result.session.revision,
    }
