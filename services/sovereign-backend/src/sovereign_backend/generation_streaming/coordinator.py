"""
Streaming generation coordinator — Step 36.
Manages queued/preparing/streaming/cancelling/terminal states, coalesced delta emission,
cancellation (queued, preparing, active), output limits, and final assistant persistence.
Never logs prompt, delta, or response text. Never persists cancelled partial output.
"""
from __future__ import annotations
import asyncio
import logging
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.database.connection import open_connection
from sovereign_backend.generation_presets.compatibility import evaluate_preset_compatibility
from sovereign_backend.generation_presets.repository import GenerationPresetRepository
from sovereign_backend.generation_streaming.broker import GenerationEventBroker
from sovereign_backend.generation_streaming.cancellation import GenerationCancellationContext
from sovereign_backend.generation_streaming.coalescing import DeltaCoalescer
from sovereign_backend.generation_streaming.models import (
    GenerationSnapshot,
    OUTPUT_LIMITS,
    TERMINAL_STATES,
)
from sovereign_backend.generation_streaming.snapshots import GenerationSnapshotStore
from sovereign_backend.prompts.repository import PromptTemplateRepository
from sovereign_backend.runtime.coordinator import RuntimeCoordinator
from sovereign_backend.runtime.models import GenerateOnceRequest, RuntimeProfileOptions
from sovereign_backend.sessions.context_planner import plan_context
from sovereign_backend.sessions.models import SESSION_LIMITS, SessionGenerateRequest
from sovereign_backend.sessions.prompt_renderer import render_session_prompt
from sovereign_backend.sessions.repository import GenerationSessionRepository
from sovereign_backend.sessions.token_estimation import estimate_tokens

__all__ = ["StreamingGenerationCoordinator"]

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class StreamingGenerationCoordinator:
    def __init__(
        self,
        *,
        db_path: Path,
        busy_timeout_ms: int = 5000,
        runtime_coordinator: Optional[RuntimeCoordinator] = None,
        broker: Optional[GenerationEventBroker] = None,
        snapshot_store: Optional[GenerationSnapshotStore] = None,
    ) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms
        self._runtime = runtime_coordinator
        self._snapshots = snapshot_store or GenerationSnapshotStore(db_path, busy_timeout_ms)
        self._broker = broker or GenerationEventBroker(self._snapshots)
        self._repo = GenerationSessionRepository(db_path, busy_timeout_ms)
        self._prompt_repo = PromptTemplateRepository(db_path, busy_timeout_ms)
        self._preset_repo = GenerationPresetRepository(db_path, busy_timeout_ms)
        self._lock = threading.Lock()
        self._cancel_contexts: dict[str, GenerationCancellationContext] = {}
        self._tasks: dict[str, asyncio.Task[None]] = {}

    @property
    def broker(self) -> GenerationEventBroker:
        return self._broker

    @property
    def snapshots(self) -> GenerationSnapshotStore:
        return self._snapshots

    def get_snapshot(self, generation_run_id: str) -> Optional[GenerationSnapshot]:
        return self._snapshots.get(generation_run_id)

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

    def start_stream(
        self,
        *,
        session_id: str,
        req: SessionGenerateRequest,
    ) -> GenerationSnapshot:
        """
        Validate session/model/profile/preset, save user message transactionally,
        build context plan, create snapshot, and schedule background streaming task.
        Returns initial 'queued' snapshot immediately.
        """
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

        preset_id = req.generation_preset_id or session.generation_preset_id
        preset = None
        if preset_id:
            preset = self._preset_repo.get_preset(preset_id)
            if preset is None or preset.status == "archived":
                raise ValueError("Selected generation preset is missing or archived")
            compat = evaluate_preset_compatibility(preset, adapter_id)
            if compat.overall_state == "unsupported":
                raise ValueError(
                    f"Generation preset '{preset.name}' has parameters unsupported by '{adapter_id}'."
                )

        tpl_id = req.prompt_template_id or session.prompt_template_id
        instruction_fragment: Optional[str] = None
        if tpl_id:
            tpl = self._prompt_repo.get_template(tpl_id)
            if tpl is None or tpl.status == "archived":
                raise ValueError("Selected prompt template is missing or archived")
            if tpl.template_kind == "instruction":
                instruction_fragment = tpl.content

        user_est = estimate_tokens(req.content)
        _user_msg, run = self._repo.append_user_message_and_start_run(
            session_id=session_id,
            content=req.content,
            token_estimate=user_est.token_count,
            token_estimate_confidence=user_est.confidence,
            model_id=session.model_id,
            model_profile_id=session.model_profile_id,
            generation_preset_id=preset_id,
        )

        run_id = run.generation_run_id
        reserved_tokens = min(
            preset.maximum_new_tokens if preset else 512,
            OUTPUT_LIMITS["max_generated_tokens"],
        )
        all_messages = self._repo.list_messages(session_id)
        plan = plan_context(
            profile_context_size=int(prof["context_size"]),
            model_context_length=model_ctx,
            reserved_generation_tokens=reserved_tokens,
            system_instruction=session.system_instruction,
            instruction_template_content=instruction_fragment,
            messages=all_messages,
            context_strategy=req.context_strategy or session.context_strategy,
            recent_message_count=req.recent_message_count,
            selected_message_ids=req.selected_message_ids,
        )
        if plan.estimated_input_tokens > (plan.effective_context_limit - plan.reserved_generation_tokens):
            self._repo.complete_generation_failure(
                generation_run_id=run_id,
                status="failed",
                failure_code="CONTEXT_BUDGET_EXCEEDED",
                estimated_input_tokens=plan.estimated_input_tokens,
            )
            raise ValueError("Context budget exceeded even after excluding older messages")

        rendered_prompt = render_session_prompt(
            system_instruction=session.system_instruction,
            instruction_fragment=instruction_fragment,
            messages=all_messages,
            included_message_ids=plan.included_message_ids,
        )

        snap = self._snapshots.create(generation_run_id=run_id, session_id=session_id)
        cancel_ctx = GenerationCancellationContext(job_id=run_id)
        with self._lock:
            self._cancel_contexts[run_id] = cancel_ctx

        self._broker.publish(
            event_type="generation.created",
            generation_run_id=run_id,
            session_id=session_id,
            generation_sequence=0,
            payload={"state": "queued"},
        )

        logger.info(
            '{"event": "generation_stream_queued", "session_id": "%s", "run_id": "%s"}',
            session_id, run_id,
        )

        try:
            loop = asyncio.get_running_loop()
            task = loop.create_task(
                self._execute_stream(
                    run_id=run_id,
                    session_id=session_id,
                    model_id=session.model_id,
                    adapter_id=adapter_id,
                    prof=prof,
                    preset=preset,
                    reserved_tokens=reserved_tokens,
                    rendered_prompt=rendered_prompt,
                    estimated_input_tokens=plan.estimated_input_tokens,
                    cancel_ctx=cancel_ctx,
                )
            )
            with self._lock:
                self._tasks[run_id] = task
        except RuntimeError:
            # No running event loop (e.g., sync unit test)
            pass

        return snap

    def cancel(self, generation_run_id: str) -> Optional[GenerationSnapshot]:
        """Cancel queued, preparing, or streaming generation. Idempotent for terminal."""
        snap = self._snapshots.get(generation_run_id)
        if snap is None:
            return None
        if snap.state in TERMINAL_STATES:
            return snap

        with self._lock:
            cancel_ctx = self._cancel_contexts.get(generation_run_id)
        if cancel_ctx is not None:
            cancel_ctx.request_cancel()

        if snap.state == "queued":
            updated = self._snapshots.update(
                generation_run_id,
                state="cancelled",
                finish_reason="cancelled",
            )
            self._repo.complete_generation_failure(
                generation_run_id=generation_run_id,
                status="cancelled",
                failure_code="CANCELLED",
            )
            if updated is not None:
                self._broker.publish(
                    event_type="generation.cancelled",
                    generation_run_id=generation_run_id,
                    session_id=updated.session_id,
                    generation_sequence=updated.latest_sequence,
                    payload={"finish_reason": "cancelled"},
                )
            return updated

        return self._snapshots.update(generation_run_id, state="cancelling")

    async def _execute_stream(
        self,
        *,
        run_id: str,
        session_id: str,
        model_id: str,
        adapter_id: str,
        prof: dict,
        preset,
        reserved_tokens: int,
        rendered_prompt: str,
        estimated_input_tokens: int,
        cancel_ctx: GenerationCancellationContext,
    ) -> None:
        seq = 0
        start_mono = time.monotonic()
        first_token_ms: Optional[int] = None

        if cancel_ctx.is_cancellation_requested():
            return

        # queued -> preparing
        self._snapshots.update(run_id, state="preparing", started_at=_now())
        self._broker.publish(
            event_type="generation.preparing",
            generation_run_id=run_id,
            session_id=session_id,
            generation_sequence=seq,
            payload={"state": "preparing"},
        )

        if self._runtime is None:
            self._finish_failed(run_id, session_id, seq, "RUNTIME_UNAVAILABLE", "Runtime coordinator unavailable", estimated_input_tokens, start_mono)
            return

        adapter = self._runtime._registry.get(adapter_id)
        if adapter is None:
            self._finish_failed(run_id, session_id, seq, "ADAPTER_NOT_FOUND", "Runtime adapter not found", estimated_input_tokens, start_mono)
            return

        source_path = self._runtime._resolve_source_path(model_id) if hasattr(self._runtime, "_resolve_source_path") else None
        if not source_path:
            # Look up private source path safely inside backend
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT source_path_private FROM sovereign_model_sources WHERE model_id = ? LIMIT 1",
                    (model_id,),
                ).fetchone()
                source_path = row[0] if row else None

        if cancel_ctx.is_cancellation_requested():
            self._finish_cancelled(run_id, session_id, seq, estimated_input_tokens, start_mono)
            return

        if not source_path:
            self._finish_failed(run_id, session_id, seq, "SOURCE_MISSING", "Model source unavailable", estimated_input_tokens, start_mono)
            return

        # preparing -> streaming
        self._snapshots.update(run_id, state="streaming")
        self._broker.publish(
            event_type="generation.started",
            generation_run_id=run_id,
            session_id=session_id,
            generation_sequence=seq,
            payload={"state": "streaming"},
        )

        def _on_coalesced(text_delta: str, char_offset: int) -> None:
            nonlocal seq, first_token_ms
            if cancel_ctx.is_cancellation_requested():
                return
            seq += 1
            if first_token_ms is None:
                first_token_ms = int((time.monotonic() - start_mono) * 1000)
            self._snapshots.update(
                run_id,
                append_text=text_delta,
                latest_sequence=seq,
                time_to_first_token_ms=first_token_ms,
            )
            self._broker.publish(
                event_type="generation.delta",
                generation_run_id=run_id,
                session_id=session_id,
                generation_sequence=seq,
                payload={
                    "text_delta": text_delta,
                    "character_offset": char_offset,
                    "generation_sequence": seq,
                },
            )

        coalescer = DeltaCoalescer(_on_coalesced)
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
            model_id=model_id,
            prompt=rendered_prompt,
            maximum_new_tokens=reserved_tokens,
            temperature=preset.temperature if preset else 0.7,
            seed=preset.seed if preset else None,
        )

        try:
            result = await asyncio.to_thread(
                adapter.generate_stream,
                gen_req,
                source_path,
                coalescer.push,
                cancel_ctx,
                runtime_options,
            )
            coalescer.flush()
        except Exception as exc:
            coalescer.clear()
            self._finish_failed(run_id, session_id, seq, type(exc).__name__, "Local generation failed", estimated_input_tokens, start_mono)
            return

        duration_ms = int((time.monotonic() - start_mono) * 1000)
        if cancel_ctx.is_cancellation_requested() or result.finish_reason == "cancelled":
            coalescer.clear()
            self._finish_cancelled(run_id, session_id, seq, estimated_input_tokens, start_mono)
            return

        if result.finish_reason == "timeout":
            self._snapshots.update(run_id, state="timed-out", finish_reason="timeout", safe_error="Generation timed out")
            self._repo.complete_generation_failure(
                generation_run_id=run_id,
                status="timed-out",
                failure_code="TIMEOUT",
                estimated_input_tokens=estimated_input_tokens,
                duration_ms=duration_ms,
            )
            self._broker.publish(
                event_type="generation.failed",
                generation_run_id=run_id,
                session_id=session_id,
                generation_sequence=seq,
                payload={"state": "timed-out", "safe_error": "Generation timed out"},
            )
            return

        if result.finish_reason == "runtime-error":
            self._finish_failed(run_id, session_id, seq, "RUNTIME_ERROR", "Local runtime generation failed", estimated_input_tokens, start_mono)
            return

        snap = self._snapshots.get(run_id)
        final_text = (snap.assembled_text if snap else "") or result.text
        if len(final_text) > SESSION_LIMITS["message_content_max"]:
            final_text = final_text[: SESSION_LIMITS["message_content_max"]]

        tok_count = result.generated_token_count or estimate_tokens(final_text).token_count
        tps = round((tok_count / max(duration_ms / 1000.0, 0.001)), 2) if tok_count else None

        self._broker.publish(
            event_type="generation.metrics",
            generation_run_id=run_id,
            session_id=session_id,
            generation_sequence=seq,
            payload={
                "time_to_first_token_ms": first_token_ms,
                "generated_token_count": tok_count,
                "tokens_per_second": tps,
                "duration_ms": duration_ms,
            },
        )

        assistant_est = estimate_tokens(final_text)
        assistant_msg, _run, _sess = self._repo.complete_generation_success(
            session_id=session_id,
            generation_run_id=run_id,
            assistant_content=final_text,
            token_estimate=assistant_est.token_count,
            token_estimate_confidence=assistant_est.confidence,
            finish_reason=result.finish_reason,
            estimated_input_tokens=estimated_input_tokens,
            generated_token_count=tok_count,
            duration_ms=duration_ms,
        )

        self._snapshots.update(
            run_id,
            state="completed",
            finish_reason=result.finish_reason,
            generated_token_count=tok_count,
            time_to_first_token_ms=first_token_ms,
            tokens_per_second=tps,
        )
        self._broker.publish(
            event_type="generation.completed",
            generation_run_id=run_id,
            session_id=session_id,
            generation_sequence=seq,
            payload={
                "assistant_message_id": assistant_msg.message_id,
                "finish_reason": result.finish_reason,
                "generated_token_count": tok_count,
                "duration_ms": duration_ms,
            },
        )

    def _finish_cancelled(
        self,
        run_id: str,
        session_id: str,
        seq: int,
        estimated_input_tokens: int,
        start_mono: float,
    ) -> None:
        duration_ms = int((time.monotonic() - start_mono) * 1000)
        self._snapshots.update(run_id, state="cancelled", finish_reason="cancelled")
        self._repo.complete_generation_failure(
            generation_run_id=run_id,
            status="cancelled",
            failure_code="CANCELLED",
            estimated_input_tokens=estimated_input_tokens,
            duration_ms=duration_ms,
        )
        self._broker.publish(
            event_type="generation.cancelled",
            generation_run_id=run_id,
            session_id=session_id,
            generation_sequence=seq,
            payload={"finish_reason": "cancelled"},
        )

    def _finish_failed(
        self,
        run_id: str,
        session_id: str,
        seq: int,
        failure_code: str,
        safe_error: str,
        estimated_input_tokens: int,
        start_mono: float,
    ) -> None:
        duration_ms = int((time.monotonic() - start_mono) * 1000)
        self._snapshots.update(run_id, state="failed", finish_reason="runtime-error", safe_error=safe_error)
        self._repo.complete_generation_failure(
            generation_run_id=run_id,
            status="failed",
            failure_code=failure_code,
            estimated_input_tokens=estimated_input_tokens,
            duration_ms=duration_ms,
        )
        self._broker.publish(
            event_type="generation.failed",
            generation_run_id=run_id,
            session_id=session_id,
            generation_sequence=seq,
            payload={"state": "failed", "safe_error": safe_error},
        )

    async def shutdown(self) -> None:
        with self._lock:
            for ctx in self._cancel_contexts.values():
                ctx.request_cancel()
            tasks = list(self._tasks.values())
        for task in tasks:
            if not task.done():
                task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        await self._broker.stop()
