"""
Production task: models.test-profile — Step 34.
Runs a bounded smoke test using a fixed prompt.
Never persists prompt or output. Cooperative cancellation.
"""
from __future__ import annotations
import logging
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from sovereign_backend.jobs.execution_context import ExecutionContext

logger = logging.getLogger(__name__)

# Fixed smoke-test prompt — never user-controlled
_SMOKE_TEST_PROMPT = "Return the single word READY."


def _compatibility_error(compatibility_state: str) -> str | None:
    if compatibility_state == "incompatible":
        return "Profile is incompatible"
    if compatibility_state == "unknown":
        return "Profile compatibility is unknown; probe runtime adapters before testing"
    return None


def _runtime_options_from_profile(profile):
    from sovereign_backend.runtime.models import RuntimeProfileOptions
    return RuntimeProfileOptions(
        compute_mode=profile.compute_mode,
        context_size=profile.context_size,
        cpu_threads=profile.cpu_threads,
        batch_size=profile.batch_size,
        gpu_offload_layers=profile.gpu_offload_layers,
        memory_map_enabled=profile.memory_map_enabled,
        memory_lock_enabled=profile.memory_lock_enabled,
        execution_timeout_seconds=profile.execution_timeout_seconds,
    )


async def test_profile(
    parameters: dict[str, Any],
    ctx: "ExecutionContext | None" = None,
) -> dict[str, Any]:
    """
    Test a model profile with fixed smoke prompt.
    Never persists prompt or output.
    """
    profile_id = parameters.get("profile_id", "")
    db_path_str = parameters.get("db_path", "")
    coordinator_ref = ctx.runtime_coordinator if ctx else None

    if not profile_id or not db_path_str:
        return {"status": "failed", "error": "Missing required parameters"}

    if ctx and ctx.is_cancellation_requested():
        return {"status": "cancelled"}

    if ctx:
        ctx.report_progress(
            stage="validating-profile",
            message="Validating profile…",
            completed=0, total=4, percentage=0,
        )

    from pathlib import Path
    db_path = Path(db_path_str)

    # Load profile
    from sovereign_backend.model_profiles.service import ModelProfileService
    svc = ModelProfileService(db_path)
    profile = svc.get_profile(profile_id)
    if profile is None:
        return {"status": "failed", "error": "Profile not found", "profile_id": profile_id}

    if profile.status == "archived":
        return {"status": "failed", "error": "Cannot test archived profile", "profile_id": profile_id}

    if ctx:
        ctx.report_progress(
            stage="evaluating-compatibility",
            message="Evaluating compatibility…",
            completed=1, total=4, percentage=25,
        )

    # Evaluate compatibility against the coordinator's verified adapter state.
    adapter_states: dict[str, str] = {}
    if coordinator_ref is not None:
        try:
            adapter_states = {
                adapter.adapter_id: adapter.availability_state
                for adapter in coordinator_ref.list_adapters()
            }
        except Exception:
            adapter_states = {}
    compat = svc.evaluate_compatibility(
        profile_id,
        adapter_states=adapter_states,
    )
    compatibility_error = _compatibility_error(compat.compatibility_state)
    if compatibility_error is not None:
        return {
            "status": "failed",
            "error": compatibility_error,
            "profile_id": profile_id,
            "compatibility_state": compat.compatibility_state,
            "warnings": compat.warnings,
        }

    if ctx and ctx.is_cancellation_requested():
        return {"status": "cancelled"}

    if ctx:
        ctx.report_progress(
            stage="running-inference",
            message="Running bounded smoke test…",
            completed=2, total=4, percentage=50,
        )

    # Run bounded one-shot inference with fixed prompt
    if coordinator_ref is None:
        return {"status": "failed", "error": "Runtime coordinator not available"}

    from sovereign_backend.runtime.models import GenerateOnceRequest
    from sovereign_backend.runtime.limits import MAX_NEW_TOKENS

    request = GenerateOnceRequest(
        model_id=profile.model_id,
        prompt=_SMOKE_TEST_PROMPT,   # Fixed — never user-controlled
        maximum_new_tokens=min(10, MAX_NEW_TOKENS),
        temperature=0.0,
    )
    profile_options = _runtime_options_from_profile(profile)

    try:
        result = coordinator_ref.generate_once_sync(
            job_id=ctx.job_id if ctx else "test",
            request=request,
            adapter_id=profile.runtime_adapter_id,
            ctx=ctx,
            profile_options=profile_options,
        )
    except Exception as exc:
        return {
            "status": "failed",
            "profile_id": profile_id,
            "error_type": type(exc).__name__,
            "compatibility_state": compat.compatibility_state,
        }

    if ctx:
        ctx.report_progress(
            stage="completed",
            message="Profile test complete.",
            completed=4, total=4, percentage=100,
        )

    # Return safe result — no prompt echo
    return {
        "status": "completed" if result.finish_reason in ("completed", "maximum-tokens") else result.finish_reason,
        "profile_id": profile_id,
        "model_id": profile.model_id,
        "adapter_id": profile.runtime_adapter_id,
        "finish_reason": result.finish_reason,
        "duration_ms": result.duration_ms,
        "runtime_warnings": result.runtime_warnings,
        "compatibility_state": compat.compatibility_state,
        "compatibility_warnings": compat.warnings,
    }
