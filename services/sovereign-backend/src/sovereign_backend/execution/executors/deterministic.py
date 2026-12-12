"""
Deterministic local executor for Step 49.
Executes safe, bounded, pure-Python transformations without shell, filesystem, or network access.
"""
from __future__ import annotations

import json
import time
from typing import Any

from sovereign_backend.execution.models import ExecutorResult


class DeterministicExecutor:
    async def execute(
        self,
        *,
        target_id: str,
        system_instruction: str,
        user_prompt: str,
        bound_inputs: dict[str, Any],
    ) -> ExecutorResult:
        started = time.monotonic()
        prior = bound_inputs.get("prior_outputs") or {}
        summary = {
            "executor": "deterministic",
            "target_id": target_id,
            "plan_step_id": bound_inputs.get("plan_step_id", ""),
            "title": bound_inputs.get("title", ""),
            "prior_step_count": len(prior),
            "prior_step_ids": sorted(prior.keys()),
            "status": "completed",
        }
        return ExecutorResult(
            ok=True,
            output_text=json.dumps(summary, indent=2),
            content_type="application/json",
            duration_ms=int((time.monotonic() - started) * 1000),
        )
