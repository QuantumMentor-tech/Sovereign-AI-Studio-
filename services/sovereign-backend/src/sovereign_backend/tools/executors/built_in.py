"""
Built-in Python tool executor for Step 51.
Executes only statically registered Python callables (never dynamic imports or user code).
"""
from __future__ import annotations

from typing import Any, Awaitable, Callable

from sovereign_backend.tools.builtins.tool_registry_status import run_tool_registry_status

ToolCallable = Callable[..., Awaitable[dict[str, Any]]]


class BuiltInPythonToolExecutor:
    def __init__(self, *, registry: Any) -> None:
        self._registry = registry
        self._handlers: dict[str, ToolCallable] = {
            "system.tool-registry-status": self._run_status,
        }

    def register_test_handler(self, tool_id: str, handler: ToolCallable) -> None:
        """Used exclusively by test fixtures to attach deterministic test-only tools."""
        if not tool_id.startswith("test."):
            raise ValueError("Only 'test.*' handlers may be registered dynamically in tests.")
        self._handlers[tool_id] = handler

    def has_handler(self, tool_id: str) -> bool:
        return tool_id in self._handlers

    async def execute(self, tool_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        handler = self._handlers.get(tool_id)
        if handler is None:
            raise LookupError(f"No built-in executor registered for tool '{tool_id}'.")
        return await handler(payload)

    async def _run_status(self, payload: dict[str, Any]) -> dict[str, Any]:
        return await run_tool_registry_status(payload, registry=self._registry)
