"""
One-shot local session generation coordinator — Step 35.
Validates session/model/profile/preset, persists user message transactionally,
plans context, executes bounded one-shot inference, and persists final assistant response.
Never persists partial output. Never logs prompt or response content.
"""
from __future__ import annotations
import logging
from pathlib import Path
from typing import Optional, TYPE_CHECKING

from sovereign_backend.database.connection import open_connection
from sovereign_backend.generation_presets.compatibility import evaluate_preset_compatibility
from sovereign_backend.generation_presets.models import GenerationPresetResponse
from sovereign_backend.generation_presets.repository import GenerationPresetRepository
from sovereign_backend.prompts.repository import PromptTemplateRepository
from sovereign_backend.runtime.models import GenerateOnceRequest, RuntimeProfileOptions
from sovereign_backend.sessions.context_planner import plan_context
from sovereign_backend.sessions.models import (
    ContextStrategy,
    SESSION_LIMITS,
    SessionGenerateRequest,
    SessionGenerateResult,
)
from sovereign_backend.sessions.prompt_renderer import render_session_prompt
from sovereign_backend.sessions.repository import GenerationSessionRepository
from sovereign_backend.sessions.token_estimation import estimate_tokens

if TYPE_CHECKING:
    from sovereign_backend.jobs.execution_context import ExecutionContext
    from sovereign_backend.runtime.coordinator import RuntimeCoordinator

__all__ = ["SessionGenerationService"]

logger = logging.getLogger(__name__)


class SessionGenerationService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms
        self._repo = GenerationSessionRepository(db_path, busy_timeout_ms)
        self._prompt_repo = PromptTemplateRepository(db_path, busy_timeout_ms)
        self._preset_repo = GenerationPresetRepository(db_path, busy_timeout_ms)

    def _load_runtime_context(self, model_id: str, profile_id: str) -> tuple[dict, Optional[int]]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            model = conn.execute(
                "SELECT model_id, status, availability_state FROM sovereign_models WHERE model_id = ?",
                (model_id,),
            ).fetchone()
            if model is None or model["status"] != "active" or model["availability_state"] == "missing":
                raise ValueError("Model is unavailable or inactive")

            prof = conn.execute(
                "SELECT * FROM sovereign_model_profiles WHERE profile_id = ?",
                (profile_id,),
            ).fetchone()
            if prof is None or prof["model_id"] != model_id or prof["status"] == "archived":
                raise ValueError("Model profile is missing, mismatched, or archived")

            meta = conn.execute(
                "SELECT context_length FROM sovereign_model_metadata WHERE model_id = ?",
                (model_id,),
            ).fetchone()

        model_ctx = int(meta["context_length"]) if meta and meta["context_length"] else None
        return dict(prof), model_ctx

    def generate_response(
        self,
        *,
        session_id: str,
        req: SessionGenerateRequest,
        coordinator: Optional["RuntimeCoordinator"],
        ctx: Optional["ExecutionContext"] = None,
    ) -> SessionGenerateResult:
        if coordinator is None:
            raise RuntimeError("Runtime coordinator is unavailable")

        session = self._repo.get_session(session_id)
        if session is None:
            raise ValueError(f"Session not found: {session_id}")
        if session.status != "active":
            raise ValueError("Cannot generate in an archived session")
        if req.expected_revision is not None and session.revision != req.expected_revision:
            raise ValueError(
                f"Revision conflict: expected {req.expected_revision}, got {session.revision}"
            )

        prof, model_ctx = self._load_runtime_context(session.model_id, session.model_profile_id)
        adapter_id = str(prof["runtime_adapter_id"])

        # Resolve preset & check adapter compatibility
        preset_id = req.generation_preset_id or session.generation_preset_id
        preset: Optional[GenerationPresetResponse] = None
        if preset_id:
            preset = self._preset_repo.get_preset(preset_id)
            if preset is None or preset.status == "archived":
                raise ValueError("Selected generation preset is missing or archived")
            compat = evaluate_preset_compatibility(preset, adapter_id)
            if compat.overall_state == "unsupported":
                raise ValueError(
                    f"Generation preset '{preset.name}' has parameters unsupported by '{adapter_id}'."
                )

        # Resolve optional instruction template
        tpl_id = req.prompt_template_id or session.prompt_template_id
        instruction_fragment: Optional[str] = None
        if tpl_id:
            tpl = self._prompt_repo.get_template(tpl_id)
            if tpl is None or tpl.status == "archived":
                raise ValueError("Selected prompt template is missing or archived")
            if tpl.template_kind == "instruction":
                instruction_fragment = tpl.content

        # Estimate user message tokens locally
        user_est = estimate_tokens(req.content)

        # Save user message + start generation run transactionally BEFORE inference
        user_msg, run = self._repo.append_user_message_and_start_run(
            session_id=session_id,
            content=req.content,
            token_estimate=user_est.token_count,
            token_estimate_confidence=user_est.confidence,
            model_id=session.model_id,
            model_profile_id=session.model_profile_id,
            generation_preset_id=preset_id,
        )

        # Safe metadata log only (never log prompt or response content)
        logger.info(
            '{"event": "session_generation_started", "session_id": "%s", "run_id": "%s", "model_id": "%s"}',
            session_id, run.generation_run_id, session.model_id,
        )

        if ctx:
            ctx.report_progress(
                stage="planning-context",
                message="Planning local context window…",
                completed=1,
                total=4,
                percentage=25,
            )

        reserved_tokens = preset.maximum_new_tokens if preset else 512
        strategy: ContextStrategy = req.context_strategy or session.context_strategy
        all_messages = self._repo.list_messages(session_id)

        plan = plan_context(
            profile_context_size=int(prof["context_size"]),
            model_context_length=model_ctx,
            reserved_generation_tokens=reserved_tokens,
            system_instruction=session.system_instruction,
            instruction_template_content=instruction_fragment,
            messages=all_messages,
            context_strategy=strategy,
            recent_message_count=req.recent_message_count,
            selected_message_ids=req.selected_message_ids,
        )

        if plan.estimated_input_tokens > (plan.effective_context_limit - plan.reserved_generation_tokens):
            self._repo.complete_generation_failure(
                generation_run_id=run.generation_run_id,
                status="failed",
                failure_code="CONTEXT_BUDGET_EXCEEDED",
                estimated_input_tokens=plan.estimated_input_tokens,
            )
            raise ValueError("Context budget exceeded even after excluding older messages")

        if ctx and ctx.is_cancellation_requested():
            self._repo.complete_generation_failure(
                generation_run_id=run.generation_run_id,
                status="cancelled",
                failure_code="CANCELLED",
                estimated_input_tokens=plan.estimated_input_tokens,
            )
            raise RuntimeError("Generation cancelled before execution")

        rendered_prompt = render_session_prompt(
            system_instruction=session.system_instruction,
            instruction_fragment=instruction_fragment,
            messages=all_messages,
            included_message_ids=plan.included_message_ids,
        )

        if ctx:
            ctx.report_progress(
                stage="running-inference",
                message="Generating local response…",
                completed=2,
                total=4,
                percentage=50,
            )

        runtime_options = RuntimeProfileOptions(
            compute_mode=prof["compute_mode"],
            context_size=int(prof["context_size"]),
            cpu_threads=int(prof["cpu_threads"]),
            batch_size=int(prof["batch_size"]),
            gpu_offload_layers=int(prof["gpu_offload_layers"]),
            memory_map_enabled=bool(prof["memory_map_enabled"]),
            memory_lock_enabled=bool(prof["memory_lock_enabled"]),
            execution_timeout_seconds=int(prof["execution_timeout_seconds"]),
        )
        gen_req = GenerateOnceRequest(
            model_id=session.model_id,
            adapter_id=adapter_id,
            prompt=rendered_prompt,
            max_tokens=reserved_tokens,
            temperature=preset.temperature if preset else 0.7,
            top_p=preset.top_p if preset else 0.9,
            seed=preset.seed if preset else None,
            stop_sequences=preset.stop_sequences if preset else [],
            timeout_seconds=int(prof["execution_timeout_seconds"]),
            profile_options=runtime_options,
        )

        try:
            gen_result = coordinator.generate_once(
                gen_req,
                job_id=ctx.job_id if ctx else run.generation_run_id,
                ctx=ctx,
            )
        except Exception as exc:
            self._repo.complete_generation_failure(
                generation_run_id=run.generation_run_id,
                status="failed",
                failure_code=type(exc).__name__,
                estimated_input_tokens=plan.estimated_input_tokens,
            )
            raise

        if ctx and ctx.is_cancellation_requested():
            # Step 35: Never persist cancelled partial assistant output
            self._repo.complete_generation_failure(
                generation_run_id=run.generation_run_id,
                status="cancelled",
                failure_code="CANCELLED",
                estimated_input_tokens=plan.estimated_input_tokens,
                duration_ms=gen_result.duration_ms,
            )
            raise RuntimeError("Generation cancelled")

        if gen_result.status != "completed" or not gen_result.output_text:
            status_str = "cancelled" if gen_result.status == "cancelled" else "failed"
            self._repo.complete_generation_failure(
                generation_run_id=run.generation_run_id,
                status=status_str,
                failure_code=gen_result.error_code or "GENERATION_FAILED",
                estimated_input_tokens=plan.estimated_input_tokens,
                duration_ms=gen_result.duration_ms,
            )
            raise RuntimeError(gen_result.error_message or "Local generation failed")

        output_text = gen_result.output_text
        if len(output_text) > SESSION_LIMITS["message_content_max"]:
            output_text = output_text[: SESSION_LIMITS["message_content_max"]]

        assistant_est = estimate_tokens(output_text)
        assistant_msg, completed_run, updated_session = self._repo.complete_generation_success(
            session_id=session_id,
            generation_run_id=run.generation_run_id,
            assistant_content=output_text,
            token_estimate=assistant_est.token_count,
            token_estimate_confidence=assistant_est.confidence,
            finish_reason=gen_result.finish_reason or "stop",
            estimated_input_tokens=plan.estimated_input_tokens,
            generated_token_count=gen_result.output_token_count,
            duration_ms=gen_result.duration_ms,
        )

        logger.info(
            '{"event": "session_generation_completed", "session_id": "%s", "run_id": "%s", "assistant_message_id": "%s"}',
            session_id, run.generation_run_id, assistant_msg.message_id,
        )

        return SessionGenerateResult(
            session=updated_session,
            user_message=user_msg,
            assistant_message=assistant_msg,
            generation_run=completed_run,
            context_plan=plan,
        )
