"""
Tool output schema and byte-size validation for Step 51.
"""
from __future__ import annotations

import json
from typing import Any

from sovereign_backend.tools.manifest_schema import validate_payload_against_schema
from sovereign_backend.tools.models import MAX_TOOL_OUTPUT_BYTES


class ToolOutputValidationError(ValueError):
    """Raised when tool output exceeds bounds or violates output schema."""


def validate_tool_output(output: Any, output_schema: dict[str, Any]) -> int:
    if not isinstance(output, dict):
        raise ToolOutputValidationError("Tool output must be a JSON object.")
    serialized = json.dumps(output, sort_keys=True)
    byte_size = len(serialized.encode("utf-8"))
    if byte_size > MAX_TOOL_OUTPUT_BYTES:
        raise ToolOutputValidationError(
            f"Tool output size ({byte_size} bytes) exceeds limit ({MAX_TOOL_OUTPUT_BYTES} bytes)."
        )
    validate_payload_against_schema(output, output_schema)
    return byte_size
