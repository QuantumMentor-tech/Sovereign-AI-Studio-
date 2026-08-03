"""
ForgeMind Studio — tests/conftest.py

Shared fixtures and helpers for the Phase 7 test suite.

Rules:
  - Never train, generate text, or start interactive mode.
  - Never write to real project config, data, shard, checkpoint, or log files.
  - Use tmp_path for any file-writing tests.
  - Artifact-dependent tests must skip gracefully if files are missing.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

# Ensure project root is on the path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ---------------------------------------------------------------------------
# Basic fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def project_root() -> Path:
    """Return the absolute path to the project root."""
    return PROJECT_ROOT


@pytest.fixture
def tiny_model_config_dict() -> dict:
    """Return a tiny, valid model config dictionary safe for unit tests."""
    return {
        "project_name": "ForgeMind Studio",
        "engine_name": "NanoText-Core",
        "architecture": "decoder_only_transformer",
        "model_family": "small_language_model",
        "vocab_size": 128,
        "block_size": 16,
        "n_layer": 2,
        "n_head": 2,
        "n_embd": 32,
        "dropout": 0.0,
        "bias": True,
        "tie_weights": True,
        "attention_backend": "manual",
        "allow_flash_attention_if_installed": False,
        "use_scaled_dot_product_attention": False,
        "use_manual_attention_fallback": True,
        "layer_norm_eps": 1e-5,
        "initializer_range": 0.02,
        "mlp_ratio": 4,
        "activation": "gelu",
        "max_parameter_count": 125_000_000,
        "min_parameter_count": 1,
        "enforce_parameter_range": False,
        "shape_assertions_enabled": True,
        "random_seed": 1337,
    }


# ---------------------------------------------------------------------------
# File writing helper
# ---------------------------------------------------------------------------


def write_json(path: Path, data: dict) -> None:
    """Write a dictionary as JSON to ``path``, creating parent dirs."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


@pytest.fixture
def write_json_file():
    """Fixture that exposes the write_json helper."""
    return write_json


# ---------------------------------------------------------------------------
# Artifact skip helper
# ---------------------------------------------------------------------------


def skip_if_missing(path: Path, reason: str) -> None:
    """Skip the current test if ``path`` does not exist."""
    if not path.exists():
        pytest.skip(reason)


@pytest.fixture
def skip_if_missing_file():
    """Fixture that exposes the skip_if_missing helper."""
    return skip_if_missing
