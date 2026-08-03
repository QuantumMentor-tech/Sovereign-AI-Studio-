"""
ForgeMind Studio — tests/test_checkpoint_helpers.py

Tests for checkpoint helper utilities.
Uses tmp_path only. Never touches real checkpoint files.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.checkpoint import (
    CheckpointSaveResult,
    make_relative_path,
    validate_checkpoint_config,
    build_checkpoint_log_record,
    validate_checkpoint_payload,
)
from src.errors import CheckpointError
from src.paths import PROJECT_ROOT


def test_make_relative_path_returns_string():
    """make_relative_path returns a POSIX string for a path under PROJECT_ROOT."""
    path = PROJECT_ROOT / "config" / "model_config.json"
    result = make_relative_path(path)
    assert isinstance(result, str)
    assert "model_config.json" in result
    assert "\\" not in result  # POSIX format


def test_validate_checkpoint_config_accepts_valid_config():
    """validate_checkpoint_config passes for a valid config dict."""
    config = {
        "checkpoint_dir":             "checkpoints",
        "latest_checkpoint_path":     "checkpoints/latest.pt",
        "best_checkpoint_path":       "checkpoints/best.pt",
        "latest_safetensors_path":    "checkpoints/latest.safetensors",
        "best_safetensors_path":      "checkpoints/best.safetensors",
        "save_safetensors_if_available": False,
        "resume_from_checkpoint":     False,
        "resume_checkpoint_path":     "checkpoints/latest.pt",
    }
    # Must not raise
    validate_checkpoint_config(config)


def test_validate_checkpoint_config_rejects_absolute_path(tmp_path):
    """validate_checkpoint_config raises CheckpointError for absolute paths."""
    abs_path = str(tmp_path / "absolute" / "latest.pt")
    config = {
        "checkpoint_dir":          "checkpoints",
        "latest_checkpoint_path":  abs_path,   # absolute — not allowed
        "best_checkpoint_path":    "checkpoints/best.pt",
        "save_safetensors_if_available": False,
        "resume_from_checkpoint":  False,
        "resume_checkpoint_path":  "checkpoints/latest.pt",
    }
    with pytest.raises(CheckpointError):
        validate_checkpoint_config(config)


def test_build_checkpoint_log_record_returns_dict():
    """build_checkpoint_log_record returns a dict with required keys."""
    result_obj = CheckpointSaveResult(
        checkpoint_type  = "latest",
        pt_path          = "checkpoints/latest.pt",
        safetensors_path = None,
        iteration        = 10,
        train_loss       = 9.5,
        val_loss         = 9.8,
        best_val_loss    = 9.8,
        tokens_seen      = 1024,
        saved_at         = "2026-01-01T00:00:00+00:00",
    )
    record = build_checkpoint_log_record(result_obj)
    assert isinstance(record, dict)
    assert record.get("type") == "checkpoint"
    assert "checkpoint_type" in record
    assert "iteration" in record


def test_validate_checkpoint_payload_accepts_minimal_payload():
    """validate_checkpoint_payload passes for a minimal valid payload."""
    payload = {
        "checkpoint_version":   1,
        "iteration":            5,
        "next_iteration":       6,
        "model_state_dict":     {"weight": "placeholder"},
        "optimizer_state_dict": {"state": {}},
        "train_config":         {"batch_size": 4},
        "model_config":         {"vocab_size": 128},
        "tokens_seen":          512,
    }
    # Must not raise
    validate_checkpoint_payload(payload)


def test_validate_checkpoint_payload_rejects_missing_field():
    """validate_checkpoint_payload raises if a required field is absent."""
    payload = {
        "checkpoint_version": 1,
        "iteration": 5,
        # next_iteration missing
        "model_state_dict": {"w": "x"},
        "optimizer_state_dict": {},
        "train_config": {},
        "model_config": {},
        "tokens_seen": 0,
    }
    with pytest.raises(CheckpointError):
        validate_checkpoint_payload(payload)


def test_validate_checkpoint_payload_rejects_wrong_next_iteration():
    """validate_checkpoint_payload raises if next_iteration != iteration + 1."""
    payload = {
        "checkpoint_version":   1,
        "iteration":            5,
        "next_iteration":       9,   # wrong — should be 6
        "model_state_dict":     {"w": "x"},
        "optimizer_state_dict": {},
        "train_config":         {},
        "model_config":         {},
        "tokens_seen":          0,
    }
    with pytest.raises(CheckpointError):
        validate_checkpoint_payload(payload)
