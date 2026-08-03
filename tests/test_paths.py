"""
ForgeMind Studio — tests/test_paths.py

Tests for src.paths constants and utility functions.
Never modifies real directories.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from src.paths import (
    PROJECT_ROOT,
    CONFIG_DIR,
    DATA_DIR,
    DATA_INPUT_DIR,
    DATA_PROCESSED_DIR,
    DATA_SHARDS_DIR,
    CHECKPOINT_DIR,
    LOG_DIR,
    get_required_config_paths,
    check_required_config_files,
    project_path,
)


def test_project_root_exists():
    """PROJECT_ROOT must point to an existing directory."""
    assert PROJECT_ROOT.exists()
    assert PROJECT_ROOT.is_dir()


def test_core_path_constants_are_paths():
    """All core path constants must be Path objects."""
    for const in (CONFIG_DIR, DATA_DIR, DATA_INPUT_DIR, DATA_PROCESSED_DIR,
                  DATA_SHARDS_DIR, CHECKPOINT_DIR, LOG_DIR):
        assert isinstance(const, Path), f"{const} is not a Path"


def test_core_path_constants_under_project_root():
    """All core path constants must be descendants of PROJECT_ROOT."""
    for const in (CONFIG_DIR, DATA_DIR, DATA_INPUT_DIR, DATA_PROCESSED_DIR,
                  DATA_SHARDS_DIR, CHECKPOINT_DIR, LOG_DIR):
        assert str(const).startswith(str(PROJECT_ROOT)), f"{const} is not under PROJECT_ROOT"


def test_project_path_returns_path():
    """project_path('config') returns a Path object."""
    result = project_path("config")
    assert isinstance(result, Path)


def test_get_required_config_paths_returns_dict():
    """get_required_config_paths returns a dict with expected keys."""
    result = get_required_config_paths()
    assert isinstance(result, dict)
    assert "data_config" in result
    assert "model_config" in result
    assert "train_config" in result
    assert "sample_config" in result
    for v in result.values():
        assert isinstance(v, Path)


def test_check_required_config_files_returns_bool_dict():
    """check_required_config_files returns a dict of {str: bool}."""
    result = check_required_config_files()
    assert isinstance(result, dict)
    for k, v in result.items():
        assert isinstance(k, str)
        assert isinstance(v, bool)
