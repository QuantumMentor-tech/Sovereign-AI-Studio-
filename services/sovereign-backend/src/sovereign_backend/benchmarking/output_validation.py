"""
Structural output validation for benchmark runs — Step 37.
Never persists or logs generated output text. Never assigns quality scores.
"""
from __future__ import annotations
import json
from dataclasses import dataclass
from typing import Literal

__all__ = ["OutputValidationResult", "validate_benchmark_output"]

_MAX_BENCHMARK_OUTPUT_BYTES = 262_144  # 256 KiB


@dataclass(frozen=True)
class OutputValidationResult:
    valid: bool
    output_limit_respected: bool
    warnings: tuple[str, ...] = ()


def validate_benchmark_output(
    text: str | None,
    *,
    validation_kind: Literal["text", "json"] = "text",
    max_new_tokens: int,
    reported_generated_tokens: int | None = None,
    stop_sequences: tuple[str, ...] | list[str] = (),
) -> OutputValidationResult:
    """Validate structural integrity of benchmark output without storing or logging it."""
    warnings: list[str] = []
    if text is None or not isinstance(text, str) or len(text.strip()) == 0:
        return OutputValidationResult(
            valid=False,
            output_limit_respected=True,
            warnings=("empty-output",),
        )

    try:
        encoded = text.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return OutputValidationResult(
            valid=False,
            output_limit_respected=True,
            warnings=("invalid-utf8",),
        )

    limit_respected = len(encoded) <= _MAX_BENCHMARK_OUTPUT_BYTES
    if reported_generated_tokens is not None and reported_generated_tokens > max_new_tokens:
        limit_respected = False
    if not limit_respected:
        warnings.append("output-limit-exceeded")

    if validation_kind == "json":
        stripped = text.strip()
        parsed_ok = False
        try:
            obj = json.loads(stripped)
            parsed_ok = isinstance(obj, dict)
        except Exception:
            # Check if a JSON object is embedded in the response
            start = stripped.find("{")
            end = stripped.rfind("}")
            if start != -1 and end > start:
                try:
                    obj = json.loads(stripped[start : end + 1])
                    parsed_ok = isinstance(obj, dict)
                except Exception:
                    parsed_ok = False
        if not parsed_ok:
            warnings.append("structured-json-unparseable")

    for seq in stop_sequences:
        if seq and seq in text:
            warnings.append("stop-sequence-present-in-output")
            break

    return OutputValidationResult(
        valid=limit_respected and "invalid-utf8" not in warnings,
        output_limit_respected=limit_respected,
        warnings=tuple(warnings),
    )
