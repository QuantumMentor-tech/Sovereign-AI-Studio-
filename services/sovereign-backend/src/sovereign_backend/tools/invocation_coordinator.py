"""
Tool Invocation Coordinator boundary for Step 51.
Enforces protocol version, enable state, authorization binding, input/output
schema validation, state machine transitions, timeout, and cancellation.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import time
import uuid
from typing import Any

from sovereign_backend.tools.authorization import verify_tool_authorization
from sovereign_backend.tools.executors.built_in import BuiltInPythonToolExecutor
from sovereign_backend.tools.invocation_state_machine import validate_invocation_transition
from sovereign_backend.tools.manifest_schema import validate_payload_against_schema
from sovereign_backend.tools.models import (
    ToolInvocationEventRecord,
    ToolInvocationRecord,
    utc_now_iso,
)
from sovereign_backend.tools.output_validation import validate_tool_output
from sovereign_backend.tools.protocol import (
    ToolErrorEnvelope,
    ToolInvocationEnvelope,
    ToolResultEnvelope,
)
from sovereign_backend.tools.protocol_versions import check_protocol_compatibility
from sovereign_backend.tools.tool_registry import ToolRegistry


class ToolInvocationCoordinator:
    def __init__(
        self,
        *,
        registry: ToolRegistry,
        executor: BuiltInPythonToolExecutor,
        auth_service: Any = None,
    ) -> None:
        self.registry = registry
        self.executor = executor
        self.auth_service = auth_service
        self._cancelled_invocations: set[str] = set()

    def request_cancel(self, invocation_id: str) -> None:
        self._cancelled_invocations.add(invocation_id)

    async def invoke(
        self,
        envelope: ToolInvocationEnvelope,
    ) -> tuple[ToolResultEnvelope | None, ToolErrorEnvelope | None]:
        started_mono = time.monotonic()
        now = utc_now_iso()
        input_digest = hashlib.sha256(
            json.dumps(envelope.input, sort_keys=True).encode("utf-8")
        ).hexdigest()

        inv = ToolInvocationRecord(
            invocation_id=envelope.invocation_id,
            tool_id=envelope.tool_id,
            tool_version=envelope.tool_version,
            execution_run_id=envelope.execution_run_id,
            execution_run_step_id=envelope.execution_run_step_id,
            authorization_grant_id=envelope.authorization_grant_id,
            state="created",
            input_digest=input_digest,
            output_size_bytes=None,
            started_at=None,
            completed_at=None,
            failure_code=None,
            trace_id=None,
            span_id=None,
            created_at=now,
        )
        self.registry.repo.create_invocation(inv)
        seq = 0

        def emit(stage: str, msg: str) -> None:
            nonlocal seq
            seq += 1
            self.registry.repo.append_invocation_event(
                ToolInvocationEventRecord(
                    event_id=f"toolevt_{uuid.uuid4().hex[:12]}",
                    invocation_id=inv.invocation_id,
                    tool_id=inv.tool_id,
                    sequence=seq,
                    stage=stage,
                    progress_kind="indeterminate",
                    progress_value=None,
                    safe_message=msg,
                    occurred_at=utc_now_iso(),
                )
            )

        def fail_with(target_state: str, code: str, msg: str, retryable: bool = False) -> tuple[None, ToolErrorEnvelope]:
            validate_invocation_transition(inv.state, target_state)
            inv.state = target_state
            inv.failure_code = code
            inv.completed_at = utc_now_iso()
            self.registry.repo.update_invocation(inv)
            emit(target_state, msg)
            return None, ToolErrorEnvelope(
                error_code=code,
                safe_message=msg,
                retryable=retryable,
                tool_id=inv.tool_id,
                invocation_id=inv.invocation_id,
            )

        # created -> validating
        validate_invocation_transition(inv.state, "validating")
        inv.state = "validating"
        self.registry.repo.update_invocation(inv)

        try:
            check_protocol_compatibility(envelope.tool_protocol_version)
        except Exception as exc:
            return fail_with("rejected", "unsupported_protocol_version", str(exc))

        manifest = self.registry.get_manifest(envelope.tool_id)
        if manifest is None:
            return fail_with("rejected", "unknown_tool", f"Tool '{envelope.tool_id}' is not registered.")

        en_state = self.registry.repo.get_enable_state(envelope.tool_id)
        if not en_state or not en_state.enabled:
            return fail_with("rejected", "tool_disabled", f"Tool '{envelope.tool_id}' is disabled.")

        if manifest["implementation_version"] != envelope.tool_version:
            return fail_with("rejected", "tool_version_mismatch", "Requested tool version does not match active manifest.")

        if manifest.get("executor_kind") != "built-in-python" or not self.executor.has_handler(envelope.tool_id):
            return fail_with("rejected", "executor_unavailable", "Tool executor is unavailable.")

        try:
            validate_payload_against_schema(envelope.input, manifest["input_schema"])
        except Exception as exc:
            return fail_with("rejected", "invalid_input", str(exc))

        try:
            verify_tool_authorization(
                self.auth_service,
                envelope.authorization_grant_id,
                plan_step_id=envelope.execution_run_step_id,
                agent_id=envelope.agent_id,
                skill_id=envelope.skill_id,
            )
        except Exception as exc:
            return fail_with("rejected", "authorization_failed", str(exc))

        # validating -> authorized -> queued
        validate_invocation_transition(inv.state, "authorized")
        inv.state = "authorized"
        self.registry.repo.update_invocation(inv)

        validate_invocation_transition(inv.state, "queued")
        inv.state = "queued"
        self.registry.repo.update_invocation(inv)
        emit("queued", "Tool invocation queued.")

        if inv.invocation_id in self._cancelled_invocations:
            return fail_with("cancelled", "invocation_cancelled", "Tool invocation cancelled before execution.")

        # queued -> running
        validate_invocation_transition(inv.state, "running")
        inv.state = "running"
        inv.started_at = utc_now_iso()
        self.registry.repo.update_invocation(inv)
        emit("running", "Tool invocation running.")

        max_timeout = int(manifest["timeout_policy"]["maximum_timeout_seconds"])
        timeout_sec = min(max(1, envelope.requested_timeout_seconds), max_timeout)

        try:
            output = await asyncio.wait_for(
                self.executor.execute(envelope.tool_id, envelope.input),
                timeout=timeout_sec,
            )
        except asyncio.TimeoutError:
            return fail_with("timed-out", "tool_timeout", f"Tool '{envelope.tool_id}' timed out after {timeout_sec}s.", retryable=True)
        except asyncio.CancelledError:
            validate_invocation_transition(inv.state, "cancelling")
            inv.state = "cancelling"
            self.registry.repo.update_invocation(inv)
            return fail_with("cancelled", "invocation_cancelled", "Tool invocation cancelled.")
        except Exception as exc:
            return fail_with("failed", "tool_execution_failed", str(exc) or "Tool execution failed.")

        if inv.invocation_id in self._cancelled_invocations:
            validate_invocation_transition(inv.state, "cancelling")
            inv.state = "cancelling"
            self.registry.repo.update_invocation(inv)
            return fail_with("cancelled", "invocation_cancelled", "Tool invocation cancelled.")

        try:
            out_bytes = validate_tool_output(output, manifest["output_schema"])
        except Exception as exc:
            return fail_with("failed", "invalid_output", str(exc))

        done_at = utc_now_iso()
        duration_ms = int((time.monotonic() - started_mono) * 1000)
        validate_invocation_transition(inv.state, "succeeded")
        inv.state = "succeeded"
        inv.output_size_bytes = out_bytes
        inv.completed_at = done_at
        self.registry.repo.update_invocation(inv)
        emit("succeeded", "Tool invocation succeeded.")

        return (
            ToolResultEnvelope(
                invocation_id=inv.invocation_id,
                tool_id=inv.tool_id,
                tool_version=inv.tool_version,
                state="succeeded",
                output=output,
                output_size_bytes=out_bytes,
                started_at=inv.started_at or done_at,
                completed_at=done_at,
                duration_ms=duration_ms,
                trace_id=inv.trace_id,
                span_id=inv.span_id,
            ),
            None,
        )
