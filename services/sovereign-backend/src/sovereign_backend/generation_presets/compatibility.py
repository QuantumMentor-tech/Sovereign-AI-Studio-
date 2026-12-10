"""
Adapter-aware generation preset compatibility — Step 35.
Reports parameter support per adapter without mutating saved presets.
"""
from __future__ import annotations

from sovereign_backend.generation_presets.models import (
    GenerationPresetResponse,
    ParameterCompatibilityState,
    ParameterSupportEntry,
    PresetCompatibilityResult,
)

__all__ = [
    "PRESET_PARAMETERS",
    "get_adapter_parameter_support",
    "evaluate_preset_compatibility",
]

PRESET_PARAMETERS = (
    "temperature",
    "top_p",
    "top_k",
    "repetition_penalty",
    "maximum_new_tokens",
    "seed",
    "stop_sequences",
)

_ADAPTER_SUPPORT_MATRIX: dict[str, dict[str, tuple[ParameterCompatibilityState, str | None]]] = {
    "llama-cpp": {
        "temperature": ("supported", None),
        "top_p": ("supported", None),
        "top_k": ("supported", None),
        "repetition_penalty": ("supported", None),
        "maximum_new_tokens": ("supported", None),
        "seed": ("supported", None),
        "stop_sequences": ("supported", None),
    },
    "transformers": {
        "temperature": ("supported", None),
        "top_p": ("supported", None),
        "top_k": ("supported", None),
        "repetition_penalty": ("supported", None),
        "maximum_new_tokens": ("supported", None),
        "seed": ("partially-supported", "Seed reproducibility depends on device and backend determinism."),
        "stop_sequences": ("partially-supported", "Stop sequences are applied via post-generation or stopping criteria."),
    },
}


def get_adapter_parameter_support(
    runtime_adapter_id: str,
) -> dict[str, tuple[ParameterCompatibilityState, str | None]]:
    """Return support mapping for the 7 approved generation parameters."""
    if runtime_adapter_id in _ADAPTER_SUPPORT_MATRIX:
        return dict(_ADAPTER_SUPPORT_MATRIX[runtime_adapter_id])
    return {
        param: ("unknown", f"Adapter '{runtime_adapter_id}' parameter support is unknown.")
        for param in PRESET_PARAMETERS
    }


def evaluate_preset_compatibility(
    preset: GenerationPresetResponse,
    runtime_adapter_id: str,
) -> PresetCompatibilityResult:
    """Evaluate a preset against an adapter without mutating the preset."""
    support_map = get_adapter_parameter_support(runtime_adapter_id)
    entries: list[ParameterSupportEntry] = []
    warnings: list[str] = []
    overall: ParameterCompatibilityState = "supported"

    for param in PRESET_PARAMETERS:
        state, note = support_map.get(param, ("unknown", "Parameter support unknown."))
        entries.append(ParameterSupportEntry(parameter=param, state=state, note=note))

        if state == "unsupported":
            overall = "unsupported"
            warnings.append(
                f"Parameter '{param}' is unsupported by '{runtime_adapter_id}'. Adjust preset before generating."
            )
        elif state == "unknown":
            if overall != "unsupported":
                overall = "unknown"
            warnings.append(
                f"Parameter '{param}' support is unknown for '{runtime_adapter_id}'."
            )
        elif state == "partially-supported":
            if overall == "supported":
                overall = "partially-supported"
            # Warn when the preset actively uses a partially-supported parameter
            if param == "seed" and preset.seed is not None and note:
                warnings.append(note)
            elif param == "stop_sequences" and preset.stop_sequences and note:
                warnings.append(note)

    return PresetCompatibilityResult(
        preset_id=preset.preset_id,
        runtime_adapter_id=runtime_adapter_id,
        overall_state=overall,
        parameters=entries,
        warnings=warnings,
    )
