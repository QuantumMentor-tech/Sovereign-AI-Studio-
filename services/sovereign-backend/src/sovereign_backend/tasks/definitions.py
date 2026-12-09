"""
Task definition contract.
Every production task must have all required fields.
Handlers are internal — never exposed through API responses.
"""
from __future__ import annotations
import asyncio
from dataclasses import dataclass, field
from typing import Any, Callable, Coroutine

__all__ = ["TaskDefinition"]

# Maximum profile execution is 600 seconds; reserve bounded orchestration overhead.
MAX_TASK_TIMEOUT_SECONDS: int = 630

@dataclass(frozen=True)
class TaskDefinition:
    task_type: str
    task_version: str
    display_name: str
    description: str
    timeout_seconds: int
    handler: Callable[..., Coroutine[Any, Any, dict[str, Any]]]
    enabled: bool = True
    # Catalog-visible parameter schema (safe, no handler info)
    parameter_schema: dict[str, Any] = field(default_factory=lambda: {
        "type": "object",
        "additional_properties": False,
        "required": [],
    })

    def __post_init__(self) -> None:
        if not self.task_type or "." not in self.task_type:
            raise ValueError(f"task_type must use namespace.task-name format: {self.task_type!r}")
        if not self.task_version:
            raise ValueError("task_version is required")
        if self.timeout_seconds <= 0 or self.timeout_seconds > MAX_TASK_TIMEOUT_SECONDS:
            raise ValueError(f"timeout_seconds must be 1–{MAX_TASK_TIMEOUT_SECONDS}")
