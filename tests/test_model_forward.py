"""
ForgeMind Studio — tests/test_model_forward.py

Tiny CPU-only model forward pass smoke tests.
Never trains, never calls backward, never uses GPU.
"""

from __future__ import annotations

import pytest

torch = pytest.importorskip("torch", reason="PyTorch not installed — skipping model forward tests")

from src.errors import ModelShapeError
from src.model import LocalForgeConfig, LocalForgeSLM


def _tiny_config():
    """Return a minimal LocalForgeConfig for fast CPU tests."""
    return LocalForgeConfig(
        vocab_size  = 64,
        block_size  = 8,
        n_layer     = 1,
        n_head      = 2,
        n_embd      = 16,
        dropout     = 0.0,
        bias        = True,
        attention_backend         = "manual",
        use_scaled_dot_product_attention = False,
        use_manual_attention_fallback    = True,
        enforce_parameter_range = False,
        shape_assertions_enabled = True,
    )


def test_tiny_model_forward_logits_shape():
    """Forward pass without targets must return correct logits and None loss."""
    config = _tiny_config()
    model  = LocalForgeSLM(config).to("cpu").eval()

    idx = torch.randint(0, config.vocab_size, (2, 6), dtype=torch.long)
    with torch.no_grad():
        logits, loss = model(idx, targets=None)

    assert logits.shape == (2, 6, config.vocab_size), (
        f"Expected logits (2, 6, {config.vocab_size}), got {tuple(logits.shape)}"
    )
    assert loss is None, "Loss must be None when targets=None"


def test_tiny_model_forward_with_targets_loss():
    """Forward pass with targets must return a finite scalar loss."""
    config  = _tiny_config()
    model   = LocalForgeSLM(config).to("cpu").eval()

    idx     = torch.randint(0, config.vocab_size, (2, 6), dtype=torch.long)
    targets = torch.randint(0, config.vocab_size, (2, 6), dtype=torch.long)

    with torch.no_grad():
        logits, loss = model(idx, targets=targets)

    assert logits.shape == (2, 6, config.vocab_size)
    assert loss is not None, "Loss must not be None when targets are given"
    assert loss.ndim == 0, "Loss must be a scalar"
    assert torch.isfinite(loss).item(), f"Loss must be finite, got {loss.item()}"


def test_tiny_model_eval_no_grad_does_not_modify_weights():
    """Eval pass under no_grad must not modify model parameters."""
    config = _tiny_config()
    model  = LocalForgeSLM(config).to("cpu").eval()

    before = {n: p.clone() for n, p in model.named_parameters()}

    idx = torch.randint(0, config.vocab_size, (1, 4), dtype=torch.long)
    with torch.no_grad():
        model(idx, targets=None)

    for name, param in model.named_parameters():
        assert torch.equal(before[name], param), (
            f"Parameter {name!r} was modified during eval pass"
        )


def test_tiny_model_rejects_too_long_context():
    """Model must raise an error for inputs longer than block_size."""
    config = _tiny_config()
    model  = LocalForgeSLM(config).to("cpu").eval()

    too_long = torch.randint(0, config.vocab_size,
                              (1, config.block_size + 1), dtype=torch.long)
    with pytest.raises(Exception):
        with torch.no_grad():
            model(too_long, targets=None)
