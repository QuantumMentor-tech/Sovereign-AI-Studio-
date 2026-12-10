"""
Gemini generation-parameter and usage-metadata mapping — Step 41.
"""
from __future__ import annotations
from typing import Any, Optional

from sovereign_backend.providers.models import (
    NormalizedProviderModel,
    NormalizedUsage,
    ProviderGenerateRequest,
)

__all__ = ["build_gemini_generation_config", "normalize_gemini_usage"]


def build_gemini_generation_config(
    request: ProviderGenerateRequest,
    *,
    model_info: Optional[NormalizedProviderModel] = None,
) -> tuple[dict[str, Any], tuple[str, ...]]:
    config: dict[str, Any] = {}
    warnings: list[str] = []

    if request.maximum_output_tokens is not None:
        max_out = int(request.maximum_output_tokens)
        if model_info and model_info.output_token_limit and max_out > model_info.output_token_limit:
            max_out = model_info.output_token_limit
            warnings.append("maximum_output_tokens clamped to model output_token_limit.")
        config["maxOutputTokens"] = max_out

    if request.temperature is not None:
        config["temperature"] = max(0.0, min(float(request.temperature), 2.0))
    if request.top_p is not None:
        config["topP"] = max(0.0, min(float(request.top_p), 1.0))
    if request.top_k is not None:
        config["topK"] = max(1, int(request.top_k))
    if request.stop_sequences:
        config["stopSequences"] = list(request.stop_sequences[:5])
        if len(request.stop_sequences) > 5:
            warnings.append("Google Gemini supports at most 5 stop sequences; extra sequences were omitted.")
    if request.seed is not None:
        config["seed"] = int(request.seed)
    if request.response_format == "json-object":
        if model_info is not None and model_info.json_output_supported is False:
            warnings.append("Selected Gemini model does not support JSON output mode; omitted responseMimeType.")
        else:
            config["responseMimeType"] = "application/json"

    return config, tuple(warnings)


def normalize_gemini_usage(usage_dict: Any) -> NormalizedUsage:
    if not isinstance(usage_dict, dict):
        return NormalizedUsage(provider_reported=False)
    prompt_tokens = usage_dict.get("promptTokenCount")
    cand_tokens = usage_dict.get("candidatesTokenCount")
    cached_tokens = usage_dict.get("cachedContentTokenCount")
    total_tokens = usage_dict.get("totalTokenCount")
    return NormalizedUsage(
        input_tokens=int(prompt_tokens) if isinstance(prompt_tokens, int) else None,
        output_tokens=int(cand_tokens) if isinstance(cand_tokens, int) else None,
        cached_input_tokens=int(cached_tokens) if isinstance(cached_tokens, int) else None,
        total_tokens=int(total_tokens) if isinstance(total_tokens, int) else None,
        provider_reported=True,
    )
