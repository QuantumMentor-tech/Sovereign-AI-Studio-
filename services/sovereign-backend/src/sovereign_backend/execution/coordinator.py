"""
Step 49 Execution Coordinator: orchestrates preflight validation, atomic grant
consumption, sequential step execution, bounded retries, approved fallback routing,
human checkpoints, recovery checkpoints, cancellation, and logical rollback.
"""
from __future__ import annotations

import asyncio
import uuid
from typing import Any

from sovereign_backend.execution.authorization_consumption import consume_grant_for_step
from sovereign_backend.execution.events import ExecutionEvent, ExecutionEventBroker
from sovereign_backend.execution.executors import (
    DeterministicExecutor,
    ExternalProviderExecutor,
    LocalModelExecutor,
)
from sovereign_backend.execution.fallback import select_next_fallback
from sovereign_backend.execution.input_binding import bind_step_inputs
from sovereign_backend.execution.instruction_builder import build_execution_instructions
from sovereign_backend.execution.models import (
    MAX_RETRIES_PER_RUN,
    ExecutionAttemptRecord,
    ExecutionFallbackTransitionRecord,
    ExecutionHumanCheckpointRecord,
    ExecutionRecoveryCheckpointRecord,
    ExecutionRetryDecisionRecord,
    ExecutionRollbackActionRecord,
    ExecutionRollbackRecord,
    ExecutionRunRecord,
    ExecutionRunStepRecord,
    ExecutionStartRequest,
    ExecutionStepOutputRecord,
    ExecutorResult,
    utc_now_iso,
)
from sovereign_backend.execution.output_persistence import (
    check_run_output_quota,
    collect_active_outputs_by_step,
)
from sovereign_backend.execution.output_validation import validate_step_output
from sovereign_backend.execution.preflight import run_preflight
from sovereign_backend.execution.recovery import build_recovery_options, build_recovery_snapshot
from sovereign_backend.execution.repository import ExecutionRepository
from sovereign_backend.execution.retry_policy import evaluate_retry
from sovereign_backend.execution.rollback import select_steps_for_rollback
from sovereign_backend.execution.state_machine import validate_run_transition, validate_step_transition


def _uid(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


class ExecutionCoordinator:
    def __init__(
        self,
        *,
        repo: ExecutionRepository,
        planning_repo: Any,
        selection_repo: Any,
        agent_registry: Any,
        auth_service: Any,
        provider_security: Any = None,
        local_executor: LocalModelExecutor | None = None,
        external_executor: ExternalProviderExecutor | None = None,
        deterministic_executor: DeterministicExecutor | None = None,
        event_broker: ExecutionEventBroker | None = None,
        retry_sleep_scale: float = 0.0,
        tool_coordinator: Any = None,
    ) -> None:
        self.repo = repo
        self.planning_repo = planning_repo
        self.selection_repo = selection_repo
        self.agent_registry = agent_registry
        self.auth_service = auth_service
        self.provider_security = provider_security
        self.local_executor = local_executor or LocalModelExecutor()
        self.external_executor = external_executor or ExternalProviderExecutor(
            provider_security=provider_security
        )
        self.deterministic_executor = deterministic_executor or DeterministicExecutor()
        self.events = event_broker or ExecutionEventBroker()
        self._retry_sleep_scale = retry_sleep_scale
        self.tool_coordinator = tool_coordinator
        self._cancel_requested: set[str] = set()
        self._step_overrides: dict[tuple[str, str], dict[str, Any]] = {}

    def recover_orphaned_runs_on_startup(self) -> int:
        return self.repo.mark_orphaned_runs_interrupted(utc_now_iso())

    async def start_execution(self, request: ExecutionStartRequest) -> ExecutionRunRecord:
        preflight = run_preflight(
            request,
            planning_repo=self.planning_repo,
            selection_repo=self.selection_repo,
            agent_registry=self.agent_registry,
            auth_service=self.auth_service,
        )

        now = utc_now_iso()
        run_id = _uid("execrun")
        run = ExecutionRunRecord(
            execution_run_id=run_id,
            plan_id=preflight.plan.plan_id,
            plan_revision=getattr(preflight.plan, "revision", 1),
            state="queued",
            total_steps=len(preflight.ordered_steps),
            completed_steps=0,
            total_retries=0,
            max_retries_per_run=MAX_RETRIES_PER_RUN,
            total_output_bytes=0,
            current_step_id=None,
            error_code=None,
            error_message=None,
            interrupted_reason=None,
            outcome_unknown_warning=False,
            created_at=now,
            started_at=None,
            completed_at=None,
            updated_at=now,
        )

        run_steps: list[ExecutionRunStepRecord] = []
        for idx, v_step in enumerate(preflight.ordered_steps):
            exec_step_id = _uid("execstep")
            if v_step.binding.input_overrides:
                self._step_overrides[(run_id, exec_step_id)] = dict(v_step.binding.input_overrides)
            run_steps.append(
                ExecutionRunStepRecord(
                    execution_step_id=exec_step_id,
                    execution_run_id=run_id,
                    plan_step_id=v_step.plan_step.plan_step_id,
                    step_order=idx,
                    execution_kind=v_step.binding.execution_kind,
                    agent_id=v_step.agent_id,
                    skill_id=v_step.skill_id,
                    selection_decision_id=v_step.binding.selection_decision_id,
                    authorization_grant_id=v_step.binding.authorization_grant_id,
                    state="pending",
                    result_state=None,
                    current_target_kind=v_step.target_kind,
                    current_target_id=v_step.target_id,
                    attempt_count=0,
                    retry_count=0,
                    fallback_count=0,
                    active_output_id=None,
                    error_code=None,
                    error_message=None,
                    started_at=None,
                    completed_at=None,
                    updated_at=now,
                )
            )

        self.repo.create_run(run, run_steps)
        self._publish(run_id, "run.created", None, "queued", "Execution run created.")

        # Atomically consume single-use authorization grants before any step runs
        validate_run_transition(run.state, "validating")
        run.state = "validating"
        run.updated_at = utc_now_iso()
        self.repo.update_run(run)

        try:
            for st in run_steps:
                consume_grant_for_step(
                    self.auth_service,
                    st.authorization_grant_id,
                    plan_step_id=st.plan_step_id,
                    agent_id=st.agent_id,
                    skill_id=st.skill_id,
                )
        except Exception as exc:
            validate_run_transition(run.state, "failed")
            run.state = "failed"
            run.error_code = "authorization_consumption_failed"
            run.error_message = str(exc)
            run.completed_at = utc_now_iso()
            run.updated_at = run.completed_at
            self.repo.update_run(run)
            self._publish(run_id, "run.failed", None, "failed", str(exc))
            raise

        if request.dry_run:
            return run

        return await self._execute_from_current_state(run_id)

    async def resume_execution(self, execution_run_id: str) -> ExecutionRunRecord:
        run = self._require_run(execution_run_id)
        if run.state not in {"interrupted", "paused-for-human"}:
            raise ValueError(f"Execution run '{execution_run_id}' cannot be resumed from state '{run.state}'.")
        return await self._execute_from_current_state(execution_run_id)

    async def cancel_execution(self, execution_run_id: str) -> ExecutionRunRecord:
        run = self._require_run(execution_run_id)
        if run.state in {"completed", "failed", "cancelled", "rolled-back"}:
            return run
        self._cancel_requested.add(execution_run_id)
        now = utc_now_iso()
        validate_run_transition(run.state, "cancelled")
        run.state = "cancelled"
        run.completed_at = now
        run.updated_at = now
        self.repo.update_run(run)
        for st in self.repo.list_steps(execution_run_id):
            if st.state in {"pending", "ready", "waiting-human", "running", "retrying", "falling-back"}:
                validate_step_transition(st.state, "cancelled")
                st.state = "cancelled"
                st.result_state = "cancelled"
                st.completed_at = now
                st.updated_at = now
                self.repo.update_step(st)
        self._publish(execution_run_id, "run.cancelled", None, "cancelled", "Execution run cancelled by user.")
        return run

    async def terminate_execution(self, execution_run_id: str) -> ExecutionRunRecord:
        return await self.cancel_execution(execution_run_id)

    async def approve_checkpoint(
        self, checkpoint_id: str, *, decided_by: str = "user", note: str | None = None
    ) -> ExecutionRunRecord:
        cp = self.repo.get_human_checkpoint(checkpoint_id)
        if cp is None:
            raise LookupError(f"Human checkpoint '{checkpoint_id}' not found.")
        if cp.status != "pending":
            raise ValueError(f"Human checkpoint '{checkpoint_id}' already decided ({cp.status}).")
        now = utc_now_iso()
        cp.status = "approved"
        cp.decided_by = decided_by
        cp.decision_note = note
        cp.decided_at = now
        self.repo.update_human_checkpoint(cp)

        steps = self.repo.list_steps(cp.execution_run_id)
        target_step = next((s for s in steps if s.execution_step_id == cp.execution_step_id), None)
        if target_step and target_step.state == "waiting-human":
            validate_step_transition(target_step.state, "completed")
            target_step.state = "completed"
            target_step.result_state = "succeeded"
            target_step.completed_at = now
            target_step.updated_at = now
            self.repo.update_step(target_step)

            run = self._require_run(cp.execution_run_id)
            run.completed_steps = sum(1 for s in self.repo.list_steps(cp.execution_run_id) if s.state == "completed")
            run.updated_at = now
            self.repo.update_run(run)

        self._publish(cp.execution_run_id, "checkpoint.approved", cp.execution_step_id, "approved", "Human checkpoint approved.")
        return await self._execute_from_current_state(cp.execution_run_id)

    async def reject_checkpoint(
        self, checkpoint_id: str, *, decided_by: str = "user", note: str | None = None
    ) -> ExecutionRunRecord:
        cp = self.repo.get_human_checkpoint(checkpoint_id)
        if cp is None:
            raise LookupError(f"Human checkpoint '{checkpoint_id}' not found.")
        if cp.status != "pending":
            raise ValueError(f"Human checkpoint '{checkpoint_id}' already decided ({cp.status}).")
        now = utc_now_iso()
        cp.status = "rejected"
        cp.decided_by = decided_by
        cp.decision_note = note
        cp.decided_at = now
        self.repo.update_human_checkpoint(cp)

        steps = self.repo.list_steps(cp.execution_run_id)
        target_step = next((s for s in steps if s.execution_step_id == cp.execution_step_id), None)
        if target_step and target_step.state == "waiting-human":
            validate_step_transition(target_step.state, "failed")
            target_step.state = "failed"
            target_step.result_state = "failed"
            target_step.error_code = "human_checkpoint_rejected"
            target_step.error_message = note or "Human checkpoint rejected."
            target_step.completed_at = now
            target_step.updated_at = now
            self.repo.update_step(target_step)

        run = self._require_run(cp.execution_run_id)
        validate_run_transition(run.state, "failed")
        run.state = "failed"
        run.error_code = "human_checkpoint_rejected"
        run.error_message = note or "Human checkpoint rejected."
        run.completed_at = now
        run.updated_at = now
        self.repo.update_run(run)
        self._publish(cp.execution_run_id, "checkpoint.rejected", cp.execution_step_id, "failed", run.error_message)
        return run

    async def request_checkpoint_revision(
        self, checkpoint_id: str, *, decided_by: str = "user", note: str | None = None
    ) -> ExecutionRunRecord:
        cp = self.repo.get_human_checkpoint(checkpoint_id)
        if cp is None:
            raise LookupError(f"Human checkpoint '{checkpoint_id}' not found.")
        if cp.status != "pending":
            raise ValueError(f"Human checkpoint '{checkpoint_id}' already decided ({cp.status}).")
        now = utc_now_iso()
        cp.status = "revision-requested"
        cp.decided_by = decided_by
        cp.decision_note = note
        cp.decided_at = now
        self.repo.update_human_checkpoint(cp)

        run = self._require_run(cp.execution_run_id)
        validate_run_transition(run.state, "cancelled")
        run.state = "cancelled"
        run.error_code = "revision_requested"
        run.error_message = note or "Human requested plan revision."
        run.completed_at = now
        run.updated_at = now
        self.repo.update_run(run)
        self._publish(cp.execution_run_id, "checkpoint.revision_requested", cp.execution_step_id, "cancelled", run.error_message)
        return run

    def rollback_execution(
        self,
        execution_run_id: str,
        *,
        scope: str = "full-run",
        target_step_id: str | None = None,
        reason: str = "user_requested",
    ) -> ExecutionRollbackRecord:
        run = self._require_run(execution_run_id)
        validate_run_transition(run.state, "rolled-back")
        steps = self.repo.list_steps(execution_run_id)
        selected = select_steps_for_rollback(steps, scope=scope, target_step_id=target_step_id)
        now = utc_now_iso()
        rb_id = _uid("rollback")
        rb = ExecutionRollbackRecord(
            rollback_id=rb_id,
            execution_run_id=execution_run_id,
            scope=scope,
            target_step_id=target_step_id,
            reason=reason,
            status="completed",
            superseded_output_count=0,
            created_at=now,
            completed_at=now,
        )
        actions = [
            ExecutionRollbackActionRecord(
                action_id=_uid("rbact"),
                rollback_id=rb_id,
                execution_run_id=execution_run_id,
                action_kind="supersede-step-outputs",
                target_id=st.execution_step_id,
                status="completed",
                detail=f"Rolled back step {st.plan_step_id}",
                created_at=now,
            )
            for st in selected
        ]
        count = self.repo.apply_rollback(
            rb,
            actions,
            step_ids_to_rollback=[s.execution_step_id for s in selected],
            now_iso=now,
        )
        rb.superseded_output_count = count
        self._publish(execution_run_id, "run.rolled_back", None, "rolled-back", f"Rolled back {count} output(s).")
        return rb

    def get_recovery_options(self, execution_run_id: str) -> dict[str, Any]:
        run = self._require_run(execution_run_id)
        steps = self.repo.list_steps(execution_run_id)
        cps = self.repo.list_recovery_checkpoints(execution_run_id)
        return build_recovery_options(run, steps, cps)

    # ── Internal sequential loop ─────────────────────────────────────────────

    async def _execute_from_current_state(self, execution_run_id: str) -> ExecutionRunRecord:
        run = self._require_run(execution_run_id)
        validate_run_transition(run.state, "running")
        now = utc_now_iso()
        run.state = "running"
        run.started_at = run.started_at or now
        run.updated_at = now
        self.repo.update_run(run)
        self._publish(execution_run_id, "run.running", None, "running", "Execution run active.")

        plan = self.planning_repo.get_plan(run.plan_id)
        plan_steps_by_id = {s.plan_step_id: s for s in getattr(plan, "steps", [])} if plan else {}
        steps = self.repo.list_steps(execution_run_id)

        for idx, step in enumerate(steps):
            if execution_run_id in self._cancel_requested:
                return await self.cancel_execution(execution_run_id)
            if step.state == "completed":
                continue

            if step.execution_kind == "human-checkpoint":
                return self._pause_at_human_checkpoint(run, step, plan_steps_by_id.get(step.plan_step_id))

            ok = await self._execute_single_step(run, step, plan_steps_by_id.get(step.plan_step_id))
            if not ok:
                return self._require_run(execution_run_id)

            # Save recovery checkpoint after each completed step
            next_plan_id = steps[idx + 1].plan_step_id if idx + 1 < len(steps) else None
            all_steps = self.repo.list_steps(execution_run_id)
            run.completed_steps = sum(1 for s in all_steps if s.state == "completed")
            run.current_step_id = next_plan_id
            run.updated_at = utc_now_iso()
            self.repo.update_run(run)

            run_snap, step_snap = build_recovery_snapshot(
                run,
                all_steps,
                last_completed_step_id=step.plan_step_id,
                next_plan_step_id=next_plan_id,
            )
            self.repo.create_recovery_checkpoint(
                ExecutionRecoveryCheckpointRecord(
                    recovery_checkpoint_id=_uid("reccp"),
                    execution_run_id=execution_run_id,
                    last_completed_step_id=step.plan_step_id,
                    next_plan_step_id=next_plan_id,
                    run_state_snapshot_json=run_snap,
                    step_states_json=step_snap,
                    outcome_unknown_flag=False,
                    created_at=utc_now_iso(),
                )
            )

        run = self._require_run(execution_run_id)
        if run.state == "running":
            validate_run_transition(run.state, "completed")
            done_at = utc_now_iso()
            run.state = "completed"
            run.current_step_id = None
            run.completed_at = done_at
            run.updated_at = done_at
            self.repo.update_run(run)
            self._publish(execution_run_id, "run.completed", None, "completed", "All approved steps completed.")
        return run

    def _pause_at_human_checkpoint(
        self,
        run: ExecutionRunRecord,
        step: ExecutionRunStepRecord,
        plan_step: Any,
    ) -> ExecutionRunRecord:
        now = utc_now_iso()
        validate_step_transition(step.state, "waiting-human")
        step.state = "waiting-human"
        step.started_at = step.started_at or now
        step.updated_at = now
        self.repo.update_step(step)

        cp = ExecutionHumanCheckpointRecord(
            checkpoint_id=_uid("humancp"),
            execution_run_id=run.execution_run_id,
            execution_step_id=step.execution_step_id,
            plan_step_id=step.plan_step_id,
            status="pending",
            prompt_summary=getattr(plan_step, "title", step.plan_step_id) or step.plan_step_id,
            decision_note=None,
            decided_by=None,
            created_at=now,
            decided_at=None,
        )
        self.repo.create_human_checkpoint(cp)

        validate_run_transition(run.state, "paused-for-human")
        run.state = "paused-for-human"
        run.current_step_id = step.execution_step_id
        run.updated_at = now
        self.repo.update_run(run)
        self._publish(
            run.execution_run_id,
            "run.paused_for_human",
            step.execution_step_id,
            "paused-for-human",
            f"Waiting for human checkpoint '{cp.checkpoint_id}'.",
            {"checkpoint_id": cp.checkpoint_id},
        )
        return run

    async def _execute_single_step(
        self,
        run: ExecutionRunRecord,
        step: ExecutionRunStepRecord,
        plan_step: Any,
    ) -> bool:
        now = utc_now_iso()
        validate_step_transition(step.state, "ready")
        step.state = "ready"
        step.started_at = step.started_at or now
        step.updated_at = now
        self.repo.update_step(step)

        run.current_step_id = step.execution_step_id
        run.updated_at = now
        self.repo.update_run(run)

        existing_outputs = self.repo.list_outputs(run.execution_run_id)
        prior_by_step = collect_active_outputs_by_step(existing_outputs)
        overrides = self._step_overrides.get((run.execution_run_id, step.execution_step_id))
        bound_inputs = bind_step_inputs(
            plan_step=plan_step or step,
            prior_outputs_by_step=prior_by_step,
            input_overrides=overrides,
        )

        agent = self.agent_registry.agents.get_agent(step.agent_id)
        skill = self.agent_registry.skills.get_skill(step.skill_id)
        sys_inst, user_prompt = build_execution_instructions(
            agent_id=step.agent_id,
            agent_name=getattr(agent, "name", step.agent_id),
            skill_id=step.skill_id,
            skill_name=getattr(skill, "name", step.skill_id),
            plan_step_title=getattr(plan_step, "title", step.plan_step_id),
            plan_step_description=getattr(plan_step, "description", ""),
            bound_inputs=bound_inputs,
        )

        selection_decision = self.selection_repo.get_decision(step.selection_decision_id)
        grant = self.auth_service.get_grant(step.authorization_grant_id)
        external_fallback_approved = bool(
            grant and "external-fallback" in (getattr(grant, "granted_permissions", None) or [])
        )

        current_kind = step.current_target_kind or step.execution_kind
        current_id = step.current_target_id or "deterministic-local"
        current_provider = getattr(selection_decision, "primary_provider_id", None) if selection_decision else None
        current_model = getattr(selection_decision, "primary_model_id", None) if selection_decision else None
        tried_targets: set[tuple[str, str]] = {(current_kind, current_id)}
        target_attempt_count = 0

        validate_step_transition(step.state, "running")
        step.state = "running"
        step.updated_at = utc_now_iso()
        self.repo.update_step(step)

        while True:
            if run.execution_run_id in self._cancel_requested:
                await self.cancel_execution(run.execution_run_id)
                return False

            step.attempt_count += 1
            target_attempt_count += 1
            att_started = utc_now_iso()

            result = await self._invoke_target(
                target_kind=current_kind,
                target_id=current_id,
                provider_id=current_provider,
                model_id=current_model,
                system_instruction=sys_inst,
                user_prompt=user_prompt,
                bound_inputs=bound_inputs,
            )

            att_done = utc_now_iso()
            self.repo.record_attempt(
                ExecutionAttemptRecord(
                    attempt_id=_uid("attempt"),
                    execution_run_id=run.execution_run_id,
                    execution_step_id=step.execution_step_id,
                    attempt_number=step.attempt_count,
                    target_kind=current_kind,
                    target_id=current_id,
                    provider_id=result.provider_id or current_provider,
                    model_id=result.model_id or current_model,
                    status="succeeded" if result.ok else "failed",
                    failure_category=result.failure_category,
                    retryable=bool(result.failure_category in {"transient-runtime", "transient-provider", "timeout", "rate-limited"}),
                    duration_ms=result.duration_ms,
                    error_code=result.error_code,
                    error_message=result.error_message,
                    started_at=att_started,
                    completed_at=att_done,
                )
            )

            if result.ok:
                sanitized, byte_size, digest = validate_step_output(result.output_text)
                existing_outputs = self.repo.list_outputs(run.execution_run_id)
                check_run_output_quota(len(existing_outputs), run.total_output_bytes, byte_size)
                out_id = _uid("output")
                self.repo.add_output(
                    ExecutionStepOutputRecord(
                        output_id=out_id,
                        execution_run_id=run.execution_run_id,
                        execution_step_id=step.execution_step_id,
                        plan_step_id=step.plan_step_id,
                        output_index=len(existing_outputs) + 1,
                        content_type=result.content_type,
                        content_text=sanitized,
                        byte_size=byte_size,
                        content_sha256=digest,
                        is_active=True,
                        superseded_by_output_id=None,
                        rolled_back=False,
                        created_at=att_done,
                    )
                )
                run.total_output_bytes += byte_size
                validate_step_transition(step.state, "completed")
                step.state = "completed"
                step.result_state = "succeeded"
                step.active_output_id = out_id
                step.completed_at = att_done
                step.updated_at = att_done
                self.repo.update_step(step)
                self._publish(run.execution_run_id, "step.completed", step.execution_step_id, "completed", f"Step {step.plan_step_id} completed.")
                return True

            failure_cat = result.failure_category or "internal-error"
            decision = evaluate_retry(
                failure_category=failure_cat,
                target_attempt_count=target_attempt_count,
                step_retry_count=step.retry_count,
                run_total_retries=run.total_retries,
                max_retries_per_run=run.max_retries_per_run,
            )
            self.repo.record_retry_decision(
                ExecutionRetryDecisionRecord(
                    retry_decision_id=_uid("retry"),
                    execution_run_id=run.execution_run_id,
                    execution_step_id=step.execution_step_id,
                    attempt_number=step.attempt_count,
                    failure_category=failure_cat,
                    should_retry=decision.should_retry,
                    backoff_ms=decision.backoff_ms,
                    reason=decision.reason,
                    created_at=att_done,
                )
            )
            if decision.should_retry:
                validate_step_transition(step.state, "retrying")
                step.state = "retrying"
                step.retry_count += 1
                step.updated_at = utc_now_iso()
                self.repo.update_step(step)
                run.total_retries += 1
                run.updated_at = step.updated_at
                self.repo.update_run(run)
                if self._retry_sleep_scale > 0 and decision.backoff_ms > 0:
                    await asyncio.sleep((decision.backoff_ms / 1000.0) * self._retry_sleep_scale)
                validate_step_transition(step.state, "running")
                step.state = "running"
                step.updated_at = utc_now_iso()
                self.repo.update_step(step)
                continue

            # Try approved fallback if retries exhausted or non-retryable target failure
            fb = select_next_fallback(
                selection_decision=selection_decision,
                tried_targets=tried_targets,
                current_fallback_count=step.fallback_count,
                external_fallback_approved=external_fallback_approved,
            )
            if fb is not None:
                validate_step_transition(step.state, "falling-back")
                self.repo.record_fallback_transition(
                    ExecutionFallbackTransitionRecord(
                        transition_id=_uid("fb"),
                        execution_run_id=run.execution_run_id,
                        execution_step_id=step.execution_step_id,
                        from_target_kind=current_kind,
                        from_target_id=current_id,
                        to_target_kind=fb.target_kind,
                        to_target_id=fb.target_id,
                        reason=result.error_message or failure_cat,
                        approved=fb.approved,
                        created_at=utc_now_iso(),
                    )
                )
                current_kind = fb.target_kind
                current_id = fb.target_id
                current_provider = fb.provider_id
                current_model = fb.model_id
                tried_targets.add((current_kind, current_id))
                target_attempt_count = 0
                step.state = "falling-back"
                step.fallback_count += 1
                step.current_target_kind = current_kind
                step.current_target_id = current_id
                step.updated_at = utc_now_iso()
                self.repo.update_step(step)
                validate_step_transition(step.state, "running")
                step.state = "running"
                step.updated_at = utc_now_iso()
                self.repo.update_step(step)
                continue

            # Step failed permanently
            fail_at = utc_now_iso()
            validate_step_transition(step.state, "failed")
            step.state = "failed"
            step.result_state = "failed"
            step.error_code = result.error_code or "step_execution_failed"
            step.error_message = result.error_message or "Step execution failed."
            step.completed_at = fail_at
            step.updated_at = fail_at
            self.repo.update_step(step)

            validate_run_transition(run.state, "failed")
            run.state = "failed"
            run.error_code = step.error_code
            run.error_message = step.error_message
            run.completed_at = fail_at
            run.updated_at = fail_at
            self.repo.update_run(run)
            self._publish(run.execution_run_id, "run.failed", step.execution_step_id, "failed", step.error_message or "Execution failed.")
            return False

    async def _invoke_target(
        self,
        *,
        target_kind: str,
        target_id: str,
        provider_id: str | None,
        model_id: str | None,
        system_instruction: str,
        user_prompt: str,
        bound_inputs: dict[str, Any],
    ) -> ExecutorResult:
        if target_kind == "deterministic":
            return await self.deterministic_executor.execute(
                target_id=target_id,
                system_instruction=system_instruction,
                user_prompt=user_prompt,
                bound_inputs=bound_inputs,
            )
        if target_kind == "local-model":
            return await self.local_executor.execute(
                target_id=target_id,
                model_id=model_id,
                system_instruction=system_instruction,
                user_prompt=user_prompt,
                bound_inputs=bound_inputs,
            )
        if target_kind == "external-provider":
            return await self.external_executor.execute(
                target_id=target_id,
                provider_id=provider_id,
                model_id=model_id,
                system_instruction=system_instruction,
                user_prompt=user_prompt,
                bound_inputs=bound_inputs,
            )
        return ExecutorResult(
            ok=False,
            failure_category="unsupported-kind",
            error_code="unsupported_execution_kind",
            error_message=f"Unsupported execution target kind '{target_kind}'.",
        )

    def _require_run(self, execution_run_id: str) -> ExecutionRunRecord:
        run = self.repo.get_run(execution_run_id)
        if run is None:
            raise LookupError(f"Execution run '{execution_run_id}' not found.")
        return run

    def _publish(
        self,
        execution_run_id: str,
        event_type: str,
        step_id: str | None,
        state: str,
        message: str,
        payload: dict[str, Any] | None = None,
    ) -> None:
        self.events.publish(
            ExecutionEvent(
                event_id=_uid("execevt"),
                execution_run_id=execution_run_id,
                event_type=event_type,
                step_id=step_id,
                state=state,
                message=message,
                payload=payload or {},
            )
        )
