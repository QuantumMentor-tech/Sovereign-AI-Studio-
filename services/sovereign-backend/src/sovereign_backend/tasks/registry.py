"""
Static task registry.
Registers approved task definitions at startup.
Never exposes handler references through API responses.
Rejects duplicate task types.
"""
from __future__ import annotations
from typing import Any

from sovereign_backend.tasks.definitions import TaskDefinition

__all__ = ["TaskRegistry"]


class TaskRegistry:
    def __init__(self) -> None:
        self._tasks: dict[tuple[str, str], TaskDefinition] = {}

    def register(self, definition: TaskDefinition) -> None:
        key = (definition.task_type, definition.task_version)
        if key in self._tasks:
            raise ValueError(
                f"Duplicate task registration: {definition.task_type} v{definition.task_version}"
            )
        self._tasks[key] = definition

    def resolve(self, task_type: str, task_version: str) -> TaskDefinition | None:
        return self._tasks.get((task_type, task_version))

    def get_catalog(self) -> list[dict[str, Any]]:
        """Return safe catalog entries — no handler names, no import paths."""
        return [
            {
                "task_type": td.task_type,
                "task_version": td.task_version,
                "display_name": td.display_name,
                "description": td.description,
                "timeout_seconds": td.timeout_seconds,
                "parameters": td.parameter_schema,
            }
            for td in self._tasks.values()
            if td.enabled
        ]

    @property
    def count(self) -> int:
        return len(self._tasks)
