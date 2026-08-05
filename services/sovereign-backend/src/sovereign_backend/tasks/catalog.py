"""
Production task catalog builder.
Registers exactly one production task in Step 22.
Test-only tasks are never registered here.
"""
from __future__ import annotations

from sovereign_backend.tasks.definitions import TaskDefinition
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.tasks.diagnostics import backend_self_check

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

    return registry
