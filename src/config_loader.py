"""
ForgeMind Studio — config_loader.py

JSON configuration loader and basic consistency validator.

This module provides:
  - A generic JSON loader that raises clean ConfigError on failure.
  - Named loaders for each of the four project config files.
  - A combined loader that returns all four configs at once.
  - A lightweight consistency checker that returns human-readable warnings.
  - A convenience flag ``config_system_ready()`` for startup checks.

No PyTorch import is needed here. This module is pure Python + stdlib.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.errors import ConfigError
from src.paths import (
    DATA_CONFIG_PATH,
    MODEL_CONFIG_PATH,
    SAMPLE_CONFIG_PATH,
    TRAIN_CONFIG_PATH,
)


# ---------------------------------------------------------------------------
# Generic loader
# ---------------------------------------------------------------------------


def load_json_config(path: str | Path) -> dict[str, Any]:
    """Load a JSON file and return its contents as a dictionary.

    Args:
        path: Filesystem path to the JSON file (str or Path).

    Returns:
        dict[str, Any]: Parsed config dictionary.

    Raises:
        ConfigError: If the file does not exist, cannot be read, contains
                     invalid JSON, or does not parse to a dict at the top level.
    """
    resolved = Path(path)

    if not resolved.is_file():
        raise ConfigError(
            f"Config file not found: {resolved}\n"
            "Check that the file exists and the path is correct."
        )

    try:
        raw = resolved.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError(
            f"Cannot read config file '{resolved}': {exc}"
        ) from exc

    try:
        data: Any = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ConfigError(
            f"Invalid JSON in '{resolved}': {exc}\n"
            "JSON does not allow comments (//) or trailing commas. "
            "Fix the syntax and try again."
        ) from exc

    if not isinstance(data, dict):
        raise ConfigError(
            f"Config file '{resolved}' must contain a JSON object at the top "
            f"level, but got {type(data).__name__}."
        )

    return data


# ---------------------------------------------------------------------------
# Named loaders
# ---------------------------------------------------------------------------


def load_data_config() -> dict[str, Any]:
    """Load and return config/data_config.json."""
    return load_json_config(DATA_CONFIG_PATH)


def load_model_config() -> dict[str, Any]:
    """Load and return config/model_config.json."""
    return load_json_config(MODEL_CONFIG_PATH)


def load_train_config() -> dict[str, Any]:
    """Load and return config/train_config.json."""
    return load_json_config(TRAIN_CONFIG_PATH)


def load_sample_config() -> dict[str, Any]:
    """Load and return config/sample_config.json."""
    return load_json_config(SAMPLE_CONFIG_PATH)


def load_all_configs() -> dict[str, dict[str, Any]]:
    """Load all four project config files and return them in a single dict.

    Returns:
        dict: Keys are ``"data"``, ``"model"``, ``"train"``, ``"sample"``.

    Raises:
        ConfigError: If any individual config fails to load.
    """
    return {
        "data": load_data_config(),
        "model": load_model_config(),
        "train": load_train_config(),
        "sample": load_sample_config(),
    }


# ---------------------------------------------------------------------------
# Consistency validation
# ---------------------------------------------------------------------------


def validate_basic_config_consistency(
    configs: dict[str, dict[str, Any]]
) -> list[str]:
    """Run lightweight cross-config consistency checks.

    Checks are non-fatal — each failure adds a human-readable warning string
    to the returned list. The caller decides whether to display or act on them.

    Args:
        configs: Dict with keys ``"data"``, ``"model"``, ``"train"``,
                 ``"sample"`` as returned by :func:`load_all_configs`.

    Returns:
        list[str]: Warning messages. An empty list means everything looks fine.
    """
    warnings: list[str] = []

    data = configs.get("data", {})
    model = configs.get("model", {})
    train = configs.get("train", {})
    sample = configs.get("sample", {})

    # vocab_size consistency
    data_vocab = data.get("vocab_size")
    model_vocab = model.get("vocab_size")
    if data_vocab is not None and model_vocab is not None:
        if data_vocab != model_vocab:
            warnings.append(
                f"vocab_size mismatch: data_config={data_vocab}, "
                f"model_config={model_vocab}. "
                "They must match or the embedding table will be the wrong size."
            )

    # n_embd divisible by n_head
    n_embd = model.get("n_embd")
    n_head = model.get("n_head")
    if n_embd is not None and n_head is not None and n_head > 0:
        if n_embd % n_head != 0:
            warnings.append(
                f"model_config: n_embd ({n_embd}) is not divisible by "
                f"n_head ({n_head}). Multi-head attention will fail at runtime."
            )

    # train_ratio range
    train_ratio = data.get("train_ratio")
    if train_ratio is not None:
        if not (0.0 < train_ratio < 1.0):
            warnings.append(
                f"data_config: train_ratio ({train_ratio}) must be strictly "
                "between 0.0 and 1.0."
            )

    # temperature > 0
    temperature = sample.get("temperature")
    if temperature is not None:
        if temperature <= 0:
            warnings.append(
                f"sample_config: temperature ({temperature}) must be greater "
                "than 0. Zero or negative temperatures are invalid."
            )

    # top_p range
    top_p = sample.get("top_p")
    if top_p is not None:
        if not (0.0 < top_p <= 1.0):
            warnings.append(
                f"sample_config: top_p ({top_p}) must be in the range (0, 1]."
            )

    # gradient_accumulation_steps >= 1
    grad_accum = train.get("gradient_accumulation_steps")
    if grad_accum is not None:
        if grad_accum < 1:
            warnings.append(
                f"train_config: gradient_accumulation_steps ({grad_accum}) "
                "must be at least 1."
            )

    # batch_size >= 1
    batch_size = train.get("batch_size")
    if batch_size is not None:
        if batch_size < 1:
            warnings.append(
                f"train_config: batch_size ({batch_size}) must be at least 1."
            )

    return warnings


# ---------------------------------------------------------------------------
# Readiness flag
# ---------------------------------------------------------------------------


def config_system_ready() -> bool:
    """Return True if all four configs load and pass basic consistency checks.

    Non-severe warnings (e.g., minor value suggestions) do not cause this
    to return False. Only failed loads or severe violations do.

    Returns:
        bool: True if the config system is operational.
    """
    try:
        configs = load_all_configs()
    except ConfigError:
        return False

    warnings = validate_basic_config_consistency(configs)

    # Treat vocab_size mismatch and non-divisible n_embd as severe
    severe_keywords = ["vocab_size mismatch", "not divisible"]
    for w in warnings:
        for kw in severe_keywords:
            if kw in w:
                return False

    return True
