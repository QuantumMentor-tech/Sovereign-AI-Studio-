"""
Production task catalog builder.
Registers exactly four production tasks after Step 34.
Test-only tasks are never registered here.
"""
from __future__ import annotations

from sovereign_backend.tasks.definitions import TaskDefinition
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.tasks.diagnostics import backend_self_check
from sovereign_backend.tasks.model_discovery import discover_local_models
from sovereign_backend.tasks.model_generation import generate_once
from sovereign_backend.tasks.model_profile_test import test_profile
from sovereign_backend.tasks.session_generation import generate_session_response
from sovereign_backend.tasks.model_benchmarking import benchmark_profile

__all__ = ["build_production_registry"]


def build_production_registry() -> TaskRegistry:
    """Build and return the immutable production task registry."""
    registry = TaskRegistry()

    registry.register(TaskDefinition(
        task_type="diagnostics.backend-self-check",
        task_version="1.0",
        display_name="Backend Self-Check",
        description="Run safe local checks against the Sovereign backend task system.",
        timeout_seconds=10,
        handler=backend_self_check,
        enabled=True,
        parameter_schema={
            "type": "object",
            "additional_properties": False,
            "required": [],
        },
    ))

    registry.register(TaskDefinition(
        task_type="models.discover-local",
        task_version="1.0",
        display_name="Discover Local Models",
        description="Scan a local file or directory for model candidates. "
                    "Never loads weights. Never accesses the network.",
        timeout_seconds=60,
        handler=discover_local_models,
        enabled=True,
        parameter_schema={
            "type": "object",
            "properties": {
                "run_id": {"type": "string"},
                "source_path": {"type": "string"},
                "source_kind": {"type": "string", "enum": ["single-file", "directory"]},
                "db_path": {"type": "string"},
            },
            "required": ["run_id", "source_path", "source_kind", "db_path"],
            "additional_properties": False,
        },
    ))

    registry.register(TaskDefinition(
        task_type="models.generate-once",
        task_version="1.0",
        display_name="Generate (One-Shot)",
        description="Execute one bounded local inference. "
                    "Prompt not persisted. Output not persisted. "
                    "Maximum 128 tokens. 120-second timeout.",
        timeout_seconds=130,
        handler=generate_once,
        enabled=True,
        parameter_schema={
            "type": "object",
            "properties": {
                "model_id": {"type": "string"},
                "adapter_id": {"type": "string"},
                "prompt": {"type": "string"},
                "maximum_new_tokens": {"type": "integer", "minimum": 1, "maximum": 128},
                "temperature": {"type": "number", "minimum": 0.0, "maximum": 2.0},
                "seed": {"type": ["integer", "null"]},
                "job_id": {"type": "string"},
            },
            "required": ["model_id", "adapter_id", "prompt"],
            "additional_properties": True,
        },
    ))

    registry.register(TaskDefinition(
        task_type="models.test-profile",
        task_version="1.0",
        display_name="Test Model Profile",
        description="Run a bounded smoke test on a model profile using a fixed prompt. "
                    "Prompt not persisted. Output not persisted.",
        timeout_seconds=630,
        handler=test_profile,
        enabled=True,
        parameter_schema={
            "type": "object",
            "properties": {
                "profile_id": {"type": "string"},
                "db_path": {"type": "string"},
                "job_id": {"type": "string"},
            },
            "required": ["profile_id", "db_path"],
            "additional_properties": False,
        },
    ))

    registry.register(TaskDefinition(
        task_type="models.generate-session-response",
        task_version="1.0",
        display_name="Generate Session Response",
        description="Execute one-shot local inference for an active session and persist the final response.",
        timeout_seconds=630,
        handler=generate_session_response,
        enabled=True,
        parameter_schema={
            "type": "object",
            "properties": {
                "session_id": {"type": "string"},
                "db_path": {"type": "string"},
                "content": {"type": "string"},
                "expected_revision": {"type": ["integer", "null"]},
                "generation_preset_id": {"type": ["string", "null"]},
                "prompt_template_id": {"type": ["string", "null"]},
                "context_strategy": {"type": ["string", "null"]},
                "recent_message_count": {"type": ["integer", "null"]},
                "selected_message_ids": {"type": ["array", "null"]},
            },
            "required": ["session_id", "db_path", "content"],
            "additional_properties": False,
        },
    ))

    registry.register(TaskDefinition(
        task_type="models.benchmark-profile",
        task_version="1.0",
        display_name="Benchmark Model Profile",
        description="Run a bounded local benchmark suite on a model profile using fixed prompts. "
                    "Never persists prompts or outputs.",
        timeout_seconds=630,
        handler=benchmark_profile,
        enabled=True,
        parameter_schema={
            "type": "object",
            "properties": {
                "profile_id": {"type": "string"},
                "suite": {"type": "string", "enum": ["quick", "standard", "extended"]},
                "db_path": {"type": "string"},
                "benchmark_run_id": {"type": "string"},
            },
            "required": ["profile_id", "suite", "db_path"],
            "additional_properties": False,
        },
    ))

    return registry
