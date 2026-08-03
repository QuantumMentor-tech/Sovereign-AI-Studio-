"""
ForgeMind Studio — tests/test_config_loader.py

Tests for src.config_loader utilities.
Uses tmp_path; never modifies real project config files.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.config_loader import load_json_config, validate_basic_config_consistency
from src.errors import ConfigError


def test_load_json_config_valid_file(tmp_path):
    """load_json_config returns a dict for a valid JSON file."""
    cfg_path = tmp_path / "test_config.json"
    data = {"project_name": "Test", "vocab_size": 256}
    cfg_path.write_text(json.dumps(data), encoding="utf-8")

    result = load_json_config(cfg_path)
    assert isinstance(result, dict)
    assert result["vocab_size"] == 256


def test_load_json_config_missing_file(tmp_path):
    """load_json_config raises an error for a missing file."""
    missing = tmp_path / "nonexistent.json"
    with pytest.raises(Exception):  # ConfigError or FileNotFoundError
        load_json_config(missing)


def test_load_json_config_invalid_json(tmp_path):
    """load_json_config raises an error for malformed JSON."""
    bad_path = tmp_path / "bad.json"
    bad_path.write_text("{ not valid json", encoding="utf-8")
    with pytest.raises(Exception):
        load_json_config(bad_path)


def test_validate_basic_config_consistency_passes_for_matching_vocab():
    """validate_basic_config_consistency returns warnings list for matching configs."""
    configs = {
        "data":  {"vocab_size": 512, "train_ratio": 0.9},
        "model": {"vocab_size": 512, "n_embd": 64, "n_head": 8},
        "train": {"learning_rate": 0.001, "batch_size": 4},
    }
    result = validate_basic_config_consistency(configs)
    assert isinstance(result, list)


def test_config_system_ready_returns_bool():
    """config_system_ready returns a bool without modifying files."""
    try:
        from src.config_loader import config_system_ready
        result = config_system_ready()
        assert isinstance(result, bool)
    except ImportError:
        pytest.skip("config_system_ready not available in this version")
