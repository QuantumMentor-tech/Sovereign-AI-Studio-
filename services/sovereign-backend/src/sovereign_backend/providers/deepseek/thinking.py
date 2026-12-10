"""
DeepSeek thinking-mode mapping and reasoning-content privacy policy — Step 42.
Raw reasoning_content is never displayed, persisted, logged, or returned.
"""
from __future__ import annotations
from typing import Any, Literal, Optional

__all__ = [
    "ThinkingMode",
    "ThinkingEffort",
    "apply_deepseek_thinking_config",
    "extract_reasoning_tokens",
]

ThinkingMode = Literal["disabled", "provider-default", "enabled"]
ThinkingEffort = Literal["high", "maximum"]


def apply_deepseek_thinking_config(
    payload: dict[str, Any],
    *,
    thinking_mode: ThinkingMode = "provider-default",
    thinking_effort: Optional[ThinkingEffort] = None,
) -> list[str]:
    """
    Map normalized thinking-mode settings into DeepSeek API fields.
    Omits sampling parameters (temperature, top_p) when thinking is enabled.
    """
    warnings: list[str] = []
    if thinking_mode == "enabled":
        payload["thinking"] = {"type": "enabled"}
        if thinking_effort == "maximum":
            payload["reasoning_effort"] = "max"
        elif thinking_effort == "high":
            payload["reasoning_effort"] = "high"

        for key in ("temperature", "top_p"):
            if key in payload:
                payload.pop(key, None)
                warnings.append(f"{key} omitted because DeepSeek thinking mode is enabled.")
    elif thinking_mode == "disabled":
        payload["thinking"] = {"type": "disabled"}
    return warnings


def extract_reasoning_tokens(usage_dict: Any) -> Optional[int]:
    if not isinstance(usage_dict, dict):
        return None
    details = usage_dict.get("completion_tokens_details")
    if isinstance(details, dict) and isinstance(details.get("reasoning_tokens"), int):
        return int(details["reasoning_tokens"])
    return None
