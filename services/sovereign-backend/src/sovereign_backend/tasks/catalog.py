"""
Production task catalog builder.
Registers exactly two production tasks after Step 32.
Test-only tasks are never registered here.
"""
from __future__ import annotations

from sovereign_backend.tasks.definitions import TaskDefinition
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.tasks.diagnostics import backend_self_check
from sovereign_backend.tasks.model_discovery import discover_local_models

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

    return registry
