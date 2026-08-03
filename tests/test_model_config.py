"""
ForgeMind Studio — tests/test_model_config.py

Tests for LocalForgeConfig dataclass and parameter estimation utilities.
Uses tiny configs; never instantiates a large model.
"""

from __future__ import annotations

import pytest

from src.errors import ValidationError
from src.model import (
    LocalForgeConfig,
    estimate_full_parameter_count,
    format_parameter_count,
)


def test_localforge_config_from_tiny_dict(tiny_model_config_dict):
    """LocalForgeConfig accepts a valid tiny config dict."""
    cfg = LocalForgeConfig(
        vocab_size  = tiny_model_config_dict["vocab_size"],
        block_size  = tiny_model_config_dict["block_size"],
        n_layer     = tiny_model_config_dict["n_layer"],
        n_head      = tiny_model_config_dict["n_head"],
        n_embd      = tiny_model_config_dict["n_embd"],
        dropout     = tiny_model_config_dict["dropout"],
        bias        = tiny_model_config_dict["bias"],
        tie_weights = tiny_model_config_dict["tie_weights"],
        attention_backend         = tiny_model_config_dict["attention_backend"],
        use_scaled_dot_product_attention = tiny_model_config_dict["use_scaled_dot_product_attention"],
        use_manual_attention_fallback    = tiny_model_config_dict["use_manual_attention_fallback"],
        layer_norm_eps    = tiny_model_config_dict["layer_norm_eps"],
        initializer_range = tiny_model_config_dict["initializer_range"],
        mlp_ratio   = tiny_model_config_dict["mlp_ratio"],
        activation  = tiny_model_config_dict["activation"],
        max_parameter_count     = tiny_model_config_dict["max_parameter_count"],
        min_parameter_count     = tiny_model_config_dict["min_parameter_count"],
        enforce_parameter_range = tiny_model_config_dict["enforce_parameter_range"],
        shape_assertions_enabled = tiny_model_config_dict["shape_assertions_enabled"],
        random_seed = tiny_model_config_dict["random_seed"],
    )
    assert cfg.vocab_size == 128
    assert cfg.block_size == 16
    assert cfg.n_layer == 2
    assert cfg.n_head == 2
    assert cfg.n_embd == 32
    assert cfg.head_dim == 16


def test_localforge_config_rejects_bad_n_embd_n_head(tiny_model_config_dict):
    """LocalForgeConfig must raise if n_embd is not divisible by n_head."""
    d = dict(tiny_model_config_dict)
    d["n_embd"] = 30  # 30 % 2 != 0
    d["n_head"] = 4
    with pytest.raises(ValidationError):
        LocalForgeConfig(
            vocab_size=d["vocab_size"], block_size=d["block_size"],
            n_layer=d["n_layer"], n_head=d["n_head"], n_embd=d["n_embd"],
        )


def test_localforge_config_rejects_invalid_dropout(tiny_model_config_dict):
    """LocalForgeConfig must raise for dropout outside [0, 1)."""
    d = dict(tiny_model_config_dict)
    with pytest.raises(ValidationError):
        LocalForgeConfig(
            vocab_size=d["vocab_size"], block_size=d["block_size"],
            n_layer=d["n_layer"], n_head=d["n_head"], n_embd=d["n_embd"],
            dropout=1.5,
        )


def test_parameter_count_positive(tiny_model_config_dict):
    """estimate_full_parameter_count must return a positive integer."""
    cfg = LocalForgeConfig(
        vocab_size=tiny_model_config_dict["vocab_size"],
        block_size=tiny_model_config_dict["block_size"],
        n_layer=tiny_model_config_dict["n_layer"],
        n_head=tiny_model_config_dict["n_head"],
        n_embd=tiny_model_config_dict["n_embd"],
        enforce_parameter_range=False,
    )
    count = estimate_full_parameter_count(cfg)
    assert isinstance(count, int)
    assert count > 0


def test_format_parameter_count_returns_string(tiny_model_config_dict):
    """format_parameter_count must return a non-empty string."""
    cfg = LocalForgeConfig(
        vocab_size=tiny_model_config_dict["vocab_size"],
        block_size=tiny_model_config_dict["block_size"],
        n_layer=tiny_model_config_dict["n_layer"],
        n_head=tiny_model_config_dict["n_head"],
        n_embd=tiny_model_config_dict["n_embd"],
        enforce_parameter_range=False,
    )
    count = estimate_full_parameter_count(cfg)
    result = format_parameter_count(count)
    assert isinstance(result, str)
    assert len(result) > 0
