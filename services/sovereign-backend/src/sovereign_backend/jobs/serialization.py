"""
Safe result serialization and size enforcement.
"""
from __future__ import annotations
import json
from typing import Any

MAX_RESULT_BYTES = 262_144   # 256 KiB
MAX_PARAMETER_BYTES = 65_536  # 64 KiB

__all__ = [
    "check_result_size", "check_parameter_size",
    "MAX_RESULT_BYTES", "MAX_PARAMETER_BYTES",
]


def check_result_size(result: dict[str, Any]) -> None:
    """Raise ValueError if the serialized result exceeds the size limit."""
    try:
        size = len(json.dumps(result, ensure_ascii=False).encode("utf-8"))
    except Exception:
        raise ValueError("job_result_invalid")
    if size > MAX_RESULT_BYTES:
        raise ValueError("job_result_too_large")


def check_parameter_size(parameters: Any) -> None:
    """Raise ValueError if the serialized parameters exceed the size limit."""
    try:
        size = len(json.dumps(parameters, ensure_ascii=False).encode("utf-8"))
    except Exception:
        raise ValueError("task_parameters_invalid")
    if size > MAX_PARAMETER_BYTES:
        raise ValueError("job_parameters_too_large")
