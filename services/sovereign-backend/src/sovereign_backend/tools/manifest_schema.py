"""
Constrained JSON-schema subset validator for tool input & output schemas (Step 51).
Remote references, custom code, and unrestricted `any` schemas are prohibited.
"""
from __future__ import annotations

import json
from typing import Any

from sovereign_backend.tools.models import MAX_MANIFEST_FILE_BYTES

ALLOWED_SCHEMA_KEYWORDS: frozenset[str] = frozenset({
    "type",
    "object",
    "string",
    "number",
    "integer",
    "boolean",
    "array",
    "enum",
    "required",
    "properties",
    "items",
    "minimum",
    "maximum",
    "minLength",
    "maxLength",
    "minItems",
    "maxItems",
    "additionalProperties",
    "maxDepth",
    "allowUserContent",
    "allowPersistence",
    "requiresRedaction",
    "allowExternalTransmission",
})


class SchemaValidationError(ValueError):
    """Raised when a tool schema or payload violates constrained JSON-schema rules."""


def validate_schema_definition(schema: Any, *, is_output: bool = False) -> None:
    if not isinstance(schema, dict):
        raise SchemaValidationError("Schema must be a JSON object.")
    raw_bytes = len(json.dumps(schema).encode("utf-8"))
    if raw_bytes > MAX_MANIFEST_FILE_BYTES:
        raise SchemaValidationError("Schema exceeds 128 KiB limit.")
    if "$ref" in schema:
        raise SchemaValidationError("Remote or local $ref schemas are prohibited.")
    if schema.get("type") != "object":
        raise SchemaValidationError("Root tool schema type must be 'object'.")
    for key in schema.keys():
        if key not in ALLOWED_SCHEMA_KEYWORDS:
            raise SchemaValidationError(f"Unsupported schema keyword '{key}'.")
    if is_output:
        for req_flag in ("allowUserContent", "allowPersistence", "requiresRedaction", "allowExternalTransmission"):
            if req_flag not in schema or not isinstance(schema[req_flag], bool):
                raise SchemaValidationError(f"Output schema must declare boolean '{req_flag}'.")
    props = schema.get("properties")
    if props is not None:
        if not isinstance(props, dict):
            raise SchemaValidationError("'properties' must be an object.")
        for prop_name, prop_schema in props.items():
            if not isinstance(prop_schema, dict):
                raise SchemaValidationError(f"Property '{prop_name}' schema must be an object.")
            if "$ref" in prop_schema:
                raise SchemaValidationError("$ref is prohibited in property schemas.")
            for k in prop_schema.keys():
                if k not in ALLOWED_SCHEMA_KEYWORDS:
                    raise SchemaValidationError(f"Unsupported schema keyword '{k}' in property '{prop_name}'.")


def validate_payload_against_schema(payload: Any, schema: dict[str, Any]) -> None:
    if not isinstance(payload, dict):
        raise SchemaValidationError("Payload must be a JSON object.")

    props = schema.get("properties") or {}
    additional = schema.get("additionalProperties", False)
    if not additional:
        for key in payload.keys():
            if key not in props:
                raise SchemaValidationError(f"Unknown field '{key}' is not allowed.")

    for req in schema.get("required") or []:
        if req not in payload:
            raise SchemaValidationError(f"Missing required field '{req}'.")

    for key, val in payload.items():
        if key not in props:
            continue
        _validate_value(key, val, props[key])


def _validate_value(name: str, val: Any, prop: dict[str, Any]) -> None:
    expected = prop.get("type")
    if "enum" in prop and val not in prop["enum"]:
        raise SchemaValidationError(f"Field '{name}' value is not in allowed enum.")
    if expected == "string":
        if not isinstance(val, str):
            raise SchemaValidationError(f"Field '{name}' must be a string.")
        if "minLength" in prop and len(val) < prop["minLength"]:
            raise SchemaValidationError(f"Field '{name}' is shorter than minLength.")
        if "maxLength" in prop and len(val) > prop["maxLength"]:
            raise SchemaValidationError(f"Field '{name}' exceeds maxLength.")
    elif expected == "integer":
        if isinstance(val, bool) or not isinstance(val, int):
            raise SchemaValidationError(f"Field '{name}' must be an integer.")
        if "minimum" in prop and val < prop["minimum"]:
            raise SchemaValidationError(f"Field '{name}' below minimum.")
        if "maximum" in prop and val > prop["maximum"]:
            raise SchemaValidationError(f"Field '{name}' exceeds maximum.")
    elif expected == "number":
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            raise SchemaValidationError(f"Field '{name}' must be a number.")
    elif expected == "boolean":
        if not isinstance(val, bool):
            raise SchemaValidationError(f"Field '{name}' must be a boolean.")
    elif expected == "array":
        if not isinstance(val, list):
            raise SchemaValidationError(f"Field '{name}' must be an array.")
        if "minItems" in prop and len(val) < prop["minItems"]:
            raise SchemaValidationError(f"Field '{name}' has fewer items than minItems.")
        if "maxItems" in prop and len(val) > prop["maxItems"]:
            raise SchemaValidationError(f"Field '{name}' exceeds maxItems.")
    elif expected == "object":
        if not isinstance(val, dict):
            raise SchemaValidationError(f"Field '{name}' must be an object.")
