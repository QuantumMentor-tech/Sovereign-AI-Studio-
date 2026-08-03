"""
ForgeMind Studio — model.py

Phase 3: Scratch Transformer Decoder Model.

Current contents (Steps 9 + 10):
  - LocalForgeConfig   — typed, validated model configuration dataclass.
  - CausalSelfAttention — causal multi-head self-attention with SDPA / manual backends.
  - Helper functions   — parameter counting, attention summary, smoke tests.

What is NOT yet implemented (future steps):
  - MLP / feed-forward block         (Step 11)
  - Transformer block (Attn + MLP)   (Step 11)
  - Full LocalForgeSLM model         (Step 12)
  - Token / positional embeddings    (Step 12)
  - Language-model head / logits     (Step 12)
  - Cross-entropy loss               (Step 12)
  - Training loop                    (Phase 4)
  - Inference engine                 (Phase 5)

Run directly for a quick check:
    python -m src.model
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

# ---------------------------------------------------------------------------
# Project utilities  (imported before torch so they never crash at import)
# ---------------------------------------------------------------------------

from src.config_loader import load_model_config
from src.console import (
    print_config_table,
    print_error,
    print_info,
    print_success,
    print_warning,
    safe_print_step,
)
from src.errors import ModelShapeError, ValidationError

# ---------------------------------------------------------------------------
# Safe PyTorch import — do NOT crash at module load time
# ---------------------------------------------------------------------------

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
except ImportError:
    torch = None  # type: ignore[assignment]
    nn    = None  # type: ignore[assignment]
    F     = None  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# PyTorch availability guard
# ---------------------------------------------------------------------------


def ensure_torch_available() -> None:
    """Raise a clean error if PyTorch is not installed.

    Raises:
        ValidationError: If ``torch``, ``nn``, or ``F`` could not be imported.
    """
    if torch is None or nn is None or F is None:
        raise ValidationError(
            "PyTorch is required for model layers. "
            "Install dependencies with:  pip install -r requirements.txt"
        )


# ---------------------------------------------------------------------------
# LocalForgeConfig — validated model configuration dataclass (Step 9)
# ---------------------------------------------------------------------------


@dataclass
class LocalForgeConfig:
    """Typed, validated configuration for the NanoText-Core Transformer.

    All fields map directly to ``config/model_config.json``.  Validation
    runs automatically after the dataclass is constructed.

    Attributes:
        vocab_size:     Number of distinct token IDs.
        block_size:     Maximum sequence length (context window).
        n_layer:        Number of Transformer decoder blocks.
        n_head:         Number of attention heads.
        n_embd:         Embedding / hidden-state dimension.
        dropout:        Dropout probability (0.0 = disabled).
        bias:           Whether linear layers include bias terms.
        tie_weights:    Whether input embedding and output head share weights.
        attention_backend: ``"auto"``, ``"sdpa"``, or ``"manual"``.
        allow_flash_attention_if_installed: Reserved; not used in Step 10.
        use_scaled_dot_product_attention:   Prefer PyTorch SDPA when True.
        use_manual_attention_fallback:      Fall back to manual when True.
        layer_norm_eps:     LayerNorm epsilon for numerical stability.
        initializer_range:  Std-dev for parameter initialisation.
        mlp_ratio:          Hidden-dim multiplier for MLP blocks.
        activation:         Activation function name (e.g. ``"gelu"``).
        max_parameter_count: Upper bound for parameter count validation.
        min_parameter_count: Lower bound for parameter count validation.
        enforce_parameter_range: Raise if count is outside [min, max].
        shape_assertions_enabled: Enable runtime tensor shape checks.
        random_seed: Seed used for reproducible weight initialisation.
    """

    # Core dimensions
    vocab_size:  int   = 16000
    block_size:  int   = 256
    n_layer:     int   = 8
    n_head:      int   = 8
    n_embd:      int   = 512

    # Regularisation
    dropout: float = 0.1
    bias:    bool  = True

    # Weight sharing
    tie_weights: bool = True

    # Attention backend selection
    attention_backend:                  str  = "auto"
    allow_flash_attention_if_installed: bool = False
    use_scaled_dot_product_attention:   bool = True
    use_manual_attention_fallback:      bool = True

    # Layer-norm / init
    layer_norm_eps:     float = 1e-5
    initializer_range:  float = 0.02

    # MLP / activation
    mlp_ratio:   int = 4
    activation:  str = "gelu"

    # Parameter count guard
    max_parameter_count:    int  = 125_000_000
    min_parameter_count:    int  = 15_000_000
    enforce_parameter_range: bool = True

    # Debug
    shape_assertions_enabled: bool = True
    random_seed: int = 1337

    def __post_init__(self) -> None:
        """Run validation checks after all fields are set."""
        self._validate()

    # ------------------------------------------------------------------
    # Derived properties
    # ------------------------------------------------------------------

    @property
    def head_dim(self) -> int:
        """Dimension of each attention head: ``n_embd // n_head``."""
        return self.n_embd // self.n_head

    @property
    def mlp_hidden_dim(self) -> int:
        """Hidden size of the MLP block: ``n_embd * mlp_ratio``."""
        return self.n_embd * self.mlp_ratio

    # ------------------------------------------------------------------
    # Internal validation
    # ------------------------------------------------------------------

    def _validate(self) -> None:
        """Validate all field constraints.

        Raises:
            ValidationError: On any invalid value.
        """
        # Positive integers
        for name, val in [
            ("vocab_size",  self.vocab_size),
            ("block_size",  self.block_size),
            ("n_layer",     self.n_layer),
            ("n_head",      self.n_head),
            ("n_embd",      self.n_embd),
            ("mlp_ratio",   self.mlp_ratio),
        ]:
            if not isinstance(val, int) or val <= 0:
                raise ValidationError(
                    f"model_config: '{name}' must be a positive integer, got {val!r}."
                )

        # n_embd divisible by n_head
        if self.n_embd % self.n_head != 0:
            raise ValidationError(
                f"model_config: n_embd ({self.n_embd}) must be divisible by "
                f"n_head ({self.n_head}).  head_dim = n_embd / n_head must be "
                f"an integer."
            )

        # dropout in [0, 1)
        if not (0.0 <= self.dropout < 1.0):
            raise ValidationError(
                f"model_config: dropout must be in [0.0, 1.0), got {self.dropout}."
            )

        # attention_backend
        valid_backends = {"auto", "sdpa", "manual"}
        if self.attention_backend not in valid_backends:
            raise ValidationError(
                f"model_config: attention_backend must be one of "
                f"{sorted(valid_backends)}, got '{self.attention_backend}'."
            )

        # activation
        valid_activations = {"gelu", "relu", "silu", "swiglu"}
        if self.activation not in valid_activations:
            raise ValidationError(
                f"model_config: activation must be one of "
                f"{sorted(valid_activations)}, got '{self.activation}'."
            )

        # parameter range bounds
        if self.max_parameter_count <= 0 or self.min_parameter_count <= 0:
            raise ValidationError(
                "model_config: max_parameter_count and min_parameter_count must be > 0."
            )
        if self.min_parameter_count >= self.max_parameter_count:
            raise ValidationError(
                f"model_config: min_parameter_count ({self.min_parameter_count}) "
                f"must be less than max_parameter_count ({self.max_parameter_count})."
            )


# ---------------------------------------------------------------------------
# Config loader
# ---------------------------------------------------------------------------


def load_local_forge_config() -> LocalForgeConfig:
    """Load ``config/model_config.json`` and return a validated config object.

    Returns:
        LocalForgeConfig: Validated configuration.

    Raises:
        ValidationError: If any field is invalid.
        ConfigError:     If the JSON file is missing or unparseable.
    """
    raw = load_model_config()
    try:
        return LocalForgeConfig(
            vocab_size  = int(raw.get("vocab_size",  16000)),
            block_size  = int(raw.get("block_size",  256)),
            n_layer     = int(raw.get("n_layer",     8)),
            n_head      = int(raw.get("n_head",      8)),
            n_embd      = int(raw.get("n_embd",      512)),
            dropout     = float(raw.get("dropout",   0.1)),
            bias        = bool(raw.get("bias",       True)),
            tie_weights = bool(raw.get("tie_weights", True)),
            attention_backend                  = str(raw.get("attention_backend",               "auto")),
            allow_flash_attention_if_installed = bool(raw.get("allow_flash_attention_if_installed", False)),
            use_scaled_dot_product_attention   = bool(raw.get("use_scaled_dot_product_attention",   True)),
            use_manual_attention_fallback      = bool(raw.get("use_manual_attention_fallback",      True)),
            layer_norm_eps    = float(raw.get("layer_norm_eps",    1e-5)),
            initializer_range = float(raw.get("initializer_range", 0.02)),
            mlp_ratio   = int(raw.get("mlp_ratio",   4)),
            activation  = str(raw.get("activation",  "gelu")),
            max_parameter_count    = int(raw.get("max_parameter_count",    125_000_000)),
            min_parameter_count    = int(raw.get("min_parameter_count",    15_000_000)),
            enforce_parameter_range = bool(raw.get("enforce_parameter_range", True)),
            shape_assertions_enabled = bool(raw.get("shape_assertions_enabled", True)),
            random_seed = int(raw.get("random_seed", 1337)),
        )
    except (TypeError, ValueError) as exc:
        raise ValidationError(
            f"Failed to build LocalForgeConfig from model_config.json: {exc}"
        ) from exc


# ---------------------------------------------------------------------------
# Parameter count utilities (Step 9)
# ---------------------------------------------------------------------------


def estimate_full_parameter_count(config: LocalForgeConfig) -> int:
    """Estimate the total trainable parameter count of the full model.

    This is an approximation based on architecture math.  Actual count may
    differ slightly from ``sum(p.numel() for p in model.parameters())``.

    Components included:
      - Token embedding table
      - Per-layer: CausalSelfAttention QKV + output projections + biases
      - Per-layer: MLP (two linear layers + biases)
      - Per-layer: two LayerNorms (weight + bias each)
      - Final LayerNorm
      - (Optionally) language-model head (if not tied to embedding)

    Args:
        config: Validated ``LocalForgeConfig``.

    Returns:
        int: Approximate parameter count.
    """
    C = config.n_embd
    V = config.vocab_size

    # Token embedding
    token_emb = V * C

    per_layer = 0

    # Attention: QKV + output projections
    per_layer += C * (3 * C)          # QKV weight
    per_layer += C * C                # output weight
    if config.bias:
        per_layer += 3 * C            # QKV bias
        per_layer += C                # output bias

    # MLP: two linear layers
    H = config.mlp_hidden_dim
    per_layer += C * H                # fc weight
    per_layer += H * C                # proj weight
    if config.bias:
        per_layer += H                # fc bias
        per_layer += C                # proj bias

    # Two LayerNorm per block: weight + bias each
    per_layer += 2 * C                # ln1 weight + bias
    per_layer += 2 * C                # ln2 weight + bias

    total = token_emb + config.n_layer * per_layer

    # Final LayerNorm
    total += 2 * C

    # LM head (only if not tied to token embedding)
    if not config.tie_weights:
        total += V * C

    return total


def estimate_attention_parameter_count(config: LocalForgeConfig) -> int:
    """Estimate parameters in one CausalSelfAttention module.

    Args:
        config: Validated ``LocalForgeConfig``.

    Returns:
        int: Approximate attention parameter count.
    """
    C = config.n_embd
    total = C * (3 * C)   # QKV weight
    total += C * C         # output weight
    if config.bias:
        total += 3 * C     # QKV bias
        total += C         # output bias
    return total


def check_parameter_range(config: LocalForgeConfig) -> list[str]:
    """Check whether the estimated parameter count is within bounds.

    Args:
        config: Validated ``LocalForgeConfig``.

    Returns:
        list[str]: Warning strings (empty if everything is in range).
    """
    if not config.enforce_parameter_range:
        return []

    warnings: list[str] = []
    count = estimate_full_parameter_count(config)

    if count < config.min_parameter_count:
        warnings.append(
            f"Estimated parameter count ({count:,}) is below "
            f"min_parameter_count ({config.min_parameter_count:,}). "
            "Increase n_layer, n_embd, or n_head."
        )
    if count > config.max_parameter_count:
        warnings.append(
            f"Estimated parameter count ({count:,}) exceeds "
            f"max_parameter_count ({config.max_parameter_count:,}). "
            "Reduce n_layer, n_embd, or n_head."
        )
    return warnings


# ---------------------------------------------------------------------------
# Attention backend resolution (Step 10)
# ---------------------------------------------------------------------------


def resolve_attention_backend(config: LocalForgeConfig) -> str:
    """Determine which attention implementation to use.

    Priority:
      ``"manual"``  — always available.
      ``"sdpa"``    — requires ``F.scaled_dot_product_attention`` (PyTorch ≥ 2.0).
      ``"auto"``    — picks SDPA if enabled and available, else manual.

    Args:
        config: Validated ``LocalForgeConfig``.

    Returns:
        str: One of ``"sdpa"`` or ``"manual"``.

    Raises:
        ValidationError: If the requested backend is unavailable.
    """
    ensure_torch_available()

    sdpa_available = hasattr(F, "scaled_dot_product_attention")

    backend = config.attention_backend

    if backend == "manual":
        return "manual"

    if backend == "sdpa":
        if sdpa_available:
            return "sdpa"
        raise ValidationError(
            "SDPA attention backend was requested, but "
            "torch.nn.functional.scaled_dot_product_attention is not available. "
            "Upgrade PyTorch (>=2.0) or set attention_backend to 'manual'."
        )

    if backend == "auto":
        if sdpa_available and config.use_scaled_dot_product_attention:
            return "sdpa"
        if config.use_manual_attention_fallback:
            return "manual"
        raise ValidationError(
            "attention_backend is 'auto' but neither SDPA nor manual attention "
            "is enabled. Set use_scaled_dot_product_attention or "
            "use_manual_attention_fallback to true in model_config.json."
        )

    raise ValidationError(
        f"Unknown attention_backend '{backend}'. "
        "Must be 'auto', 'sdpa', or 'manual'."
    )


# ---------------------------------------------------------------------------
# CausalSelfAttention (Step 10)
# ---------------------------------------------------------------------------


class CausalSelfAttention(nn.Module):  # type: ignore[misc]
    """Multi-head causal self-attention for a decoder-only Transformer.

    This is the first neural module in the NanoText-Core architecture.
    It will be used inside each Transformer block (Step 11).

    Key properties:
      - Supports PyTorch SDPA backend (fast, hardware-optimised).
      - Supports a manual masked softmax fallback (always available).
      - Causal mask prevents any token from attending to future positions.
      - Output shape exactly matches input shape for residual connections.
      - All shape transformations are commented and asserted.

    Args:
        config: Validated ``LocalForgeConfig``.
    """

    def __init__(self, config: LocalForgeConfig) -> None:
        ensure_torch_available()
        super().__init__()

        # Validate preconditions
        if config.n_embd % config.n_head != 0:
            raise ValidationError(
                f"CausalSelfAttention: n_embd ({config.n_embd}) must be "
                f"divisible by n_head ({config.n_head})."
            )
        if config.head_dim <= 0:
            raise ValidationError(
                f"CausalSelfAttention: head_dim must be > 0, "
                f"got {config.head_dim}."
            )

        # Stored hyperparameters
        self.config    = config
        self.n_head    = config.n_head
        self.n_embd    = config.n_embd
        self.head_dim  = config.head_dim
        self.block_size = config.block_size
        self.dropout_p  = config.dropout

        # Resolve attention backend at construction time
        self.backend = resolve_attention_backend(config)

        # ── Projections ──────────────────────────────────────────────
        # QKV: one fused linear to project x → [q, k, v]
        self.c_attn = nn.Linear(config.n_embd, 3 * config.n_embd, bias=config.bias)

        # Output projection: merge heads back to embedding space
        self.c_proj = nn.Linear(config.n_embd, config.n_embd, bias=config.bias)

        # ── Dropout ──────────────────────────────────────────────────
        self.attn_dropout  = nn.Dropout(config.dropout)
        self.resid_dropout = nn.Dropout(config.dropout)

        # ── Causal mask (manual backend only) ────────────────────────
        # Shape: [1, 1, block_size, block_size]  — broadcastable over B and n_head.
        # True = can attend, False = masked out.
        # persistent=False keeps this out of checkpoint state_dict.
        self.register_buffer(
            "causal_mask",
            torch.tril(
                torch.ones(config.block_size, config.block_size, dtype=torch.bool)
            ).view(1, 1, config.block_size, config.block_size),
            persistent=False,
        )

    # ------------------------------------------------------------------
    # Shape validation helper
    # ------------------------------------------------------------------

    def _validate_input_shape(self, x) -> tuple[int, int, int]:
        """Validate the input tensor and return (B, T, C).

        Args:
            x: Input tensor expected to have shape ``[B, T, C]``.

        Returns:
            tuple[int, int, int]: ``(batch_size, seq_len, channels)``.

        Raises:
            ModelShapeError: If any dimension is invalid.
        """
        if x.ndim != 3:
            raise ModelShapeError(
                f"CausalSelfAttention expected a 3-D input tensor [B, T, C], "
                f"but received a {x.ndim}-D tensor with shape {tuple(x.shape)}."
            )

        B, T, C = x.shape

        if B <= 0:
            raise ModelShapeError(
                f"CausalSelfAttention: batch size B must be > 0, got {B}."
            )
        if T <= 0:
            raise ModelShapeError(
                f"CausalSelfAttention: sequence length T must be > 0, got {T}."
            )
        if C != self.n_embd:
            raise ModelShapeError(
                f"CausalSelfAttention expected x shape [B, T, C] with "
                f"C={self.n_embd}, but received shape {tuple(x.shape)}."
            )
        if T > self.block_size:
            raise ModelShapeError(
                f"CausalSelfAttention: sequence length T={T} exceeds "
                f"block_size={self.block_size}. "
                "Shorten the input or increase block_size."
            )

        return B, T, C

    # ------------------------------------------------------------------
    # QKV split + reshape
    # ------------------------------------------------------------------

    def _split_qkv(self, qkv, B: int, T: int, C: int):
        """Split and reshape the fused QKV tensor into separate heads.

        Args:
            qkv: Fused QKV tensor of shape ``[B, T, 3*C]``.
            B:   Batch size.
            T:   Sequence length.
            C:   Embedding dimension (``n_embd``).

        Returns:
            tuple: ``(q, k, v)`` — each of shape ``[B, n_head, T, head_dim]``.

        Raises:
            ModelShapeError: If any shape is unexpected.
        """
        if qkv.shape != (B, T, 3 * C):
            raise ModelShapeError(
                f"_split_qkv expected qkv shape {(B, T, 3*C)}, "
                f"got {tuple(qkv.shape)}."
            )

        # Split along the channel dimension
        # q, k, v each: [B, T, C]
        q, k, v = qkv.split(C, dim=2)

        # Reshape and transpose for multi-head attention:
        # q: [B, T, C]
        # q after view: [B, T, n_head, head_dim]
        # q after transpose: [B, n_head, T, head_dim]
        q = q.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        k = k.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        v = v.view(B, T, self.n_head, self.head_dim).transpose(1, 2)

        # Shape assertions
        expected = (B, self.n_head, T, self.head_dim)
        for name, tensor in [("q", q), ("k", k), ("v", v)]:
            if tensor.shape != expected:
                raise ModelShapeError(
                    f"_split_qkv: {name} shape should be {expected}, "
                    f"got {tuple(tensor.shape)}."
                )

        return q, k, v

    # ------------------------------------------------------------------
    # SDPA attention path
    # ------------------------------------------------------------------

    def _attention_sdpa(self, q, k, v, T: int):
        """Run PyTorch scaled dot-product attention.

        Args:
            q: Query tensor  ``[B, n_head, T, head_dim]``.
            k: Key tensor    ``[B, n_head, T, head_dim]``.
            v: Value tensor  ``[B, n_head, T, head_dim]``.
            T: Current sequence length (used for shape assertions).

        Returns:
            Tensor: Output ``[B, n_head, T, head_dim]``.

        Raises:
            ModelShapeError: If the output shape is wrong.
        """
        # is_causal=True tells SDPA to apply causal masking internally.
        # dropout_p is only applied during training.
        # q: [B, n_head, T, head_dim]
        # k: [B, n_head, T, head_dim]
        # v: [B, n_head, T, head_dim]
        y = F.scaled_dot_product_attention(
            q, k, v,
            attn_mask=None,
            dropout_p=self.dropout_p if self.training else 0.0,
            is_causal=True,
        )
        # y: [B, n_head, T, head_dim]

        if y.shape != q.shape:
            raise ModelShapeError(
                f"_attention_sdpa: output shape {tuple(y.shape)} "
                f"does not match query shape {tuple(q.shape)}."
            )
        return y

    # ------------------------------------------------------------------
    # Manual attention path
    # ------------------------------------------------------------------

    def _attention_manual(self, q, k, v, T: int):
        """Run manual masked softmax attention.

        Steps:
          1. Compute scaled dot-product scores.
          2. Apply causal mask (mask out future tokens).
          3. Softmax over the key dimension.
          4. Apply attention dropout.
          5. Weighted sum over values.

        Args:
            q: Query tensor  ``[B, n_head, T, head_dim]``.
            k: Key tensor    ``[B, n_head, T, head_dim]``.
            v: Value tensor  ``[B, n_head, T, head_dim]``.
            T: Current sequence length.

        Returns:
            Tensor: Output ``[B, n_head, T, head_dim]``.
        """
        B = q.shape[0]

        # ── Step 1: Scaled dot-product scores ────────────────────────
        # q: [B, n_head, T, head_dim]
        # k.transpose(-2, -1): [B, n_head, head_dim, T]
        # att: [B, n_head, T, T]
        scale = 1.0 / math.sqrt(self.head_dim)
        att = (q @ k.transpose(-2, -1)) * scale
        # att: [B, n_head, T, T]

        # ── Step 2: Causal mask ──────────────────────────────────────
        # Slice the registered buffer to the current sequence length.
        # mask: [1, 1, T, T]  — True = attend, False = mask
        mask = self.causal_mask[:, :, :T, :T]

        # Fill future positions with -inf so softmax → 0
        att = att.masked_fill(~mask, float("-inf"))
        # att: [B, n_head, T, T]

        # ── Step 3: Softmax ──────────────────────────────────────────
        att = F.softmax(att, dim=-1)
        # att: [B, n_head, T, T]

        # ── Step 4: Attention dropout ────────────────────────────────
        att = self.attn_dropout(att)

        # ── Step 5: Weighted sum over values ─────────────────────────
        # att: [B, n_head, T, T]
        # v:   [B, n_head, T, head_dim]
        # y:   [B, n_head, T, head_dim]
        y = att @ v
        # y: [B, n_head, T, head_dim]

        if y.shape != q.shape:
            raise ModelShapeError(
                f"_attention_manual: output shape {tuple(y.shape)} "
                f"does not match query shape {tuple(q.shape)}."
            )
        return y

    # ------------------------------------------------------------------
    # Forward pass
    # ------------------------------------------------------------------

    def forward(self, x):
        """Run causal self-attention.

        Args:
            x: Input tensor of shape ``[B, T, C]`` where
               B = batch size, T = sequence length, C = n_embd.

        Returns:
            Tensor: Output of shape ``[B, T, C]`` — identical to input shape,
                    ready for use inside a residual connection.

        Raises:
            ModelShapeError: On invalid input shape.
            ValidationError: If the attention backend is unrecognised.
        """
        # ── Validate input ───────────────────────────────────────────
        # x: [B, T, C]
        B, T, C = self._validate_input_shape(x)

        # ── QKV projection ───────────────────────────────────────────
        # x:   [B, T, C]
        # qkv: [B, T, 3 * C]
        qkv = self.c_attn(x)

        # ── Split into heads ─────────────────────────────────────────
        # q, k, v each: [B, n_head, T, head_dim]
        q, k, v = self._split_qkv(qkv, B, T, C)

        # ── Attention ────────────────────────────────────────────────
        if self.backend == "sdpa":
            # attention output: [B, n_head, T, head_dim]
            y = self._attention_sdpa(q, k, v, T)
        elif self.backend == "manual":
            # attention output: [B, n_head, T, head_dim]
            y = self._attention_manual(q, k, v, T)
        else:
            raise ValidationError(
                f"CausalSelfAttention: unknown backend '{self.backend}'."
            )

        # ── Merge heads ──────────────────────────────────────────────
        # attention output: [B, n_head, T, head_dim]
        # after transpose:  [B, T, n_head, head_dim]
        # merged output:    [B, T, C]
        y = y.transpose(1, 2).contiguous().view(B, T, C)

        # ── Output projection + residual dropout ─────────────────────
        # projected output: [B, T, C]
        y = self.c_proj(y)
        y = self.resid_dropout(y)

        # ── Final shape assertion ────────────────────────────────────
        if config_shape_assertions_enabled(self.config):
            if y.shape != x.shape:
                raise ModelShapeError(
                    f"CausalSelfAttention forward: output shape {tuple(y.shape)} "
                    f"does not match input shape {tuple(x.shape)}."
                )

        # y: [B, T, C]
        return y


def config_shape_assertions_enabled(config: LocalForgeConfig) -> bool:
    """Return True if shape assertions are enabled in the config."""
    return config.shape_assertions_enabled


# ---------------------------------------------------------------------------
# Summary helpers
# ---------------------------------------------------------------------------


def get_model_config_summary(config: LocalForgeConfig) -> dict[str, Any]:
    """Return a human-readable summary of the model configuration.

    Args:
        config: Validated ``LocalForgeConfig``.

    Returns:
        dict: Display-ready key/value pairs.
    """
    return {
        "Architecture":       "Decoder-only Transformer",
        "Vocab size":         config.vocab_size,
        "Block size":         config.block_size,
        "Layers":             config.n_layer,
        "Heads":              config.n_head,
        "Embedding dim":      config.n_embd,
        "Head dim":           config.head_dim,
        "MLP hidden dim":     config.mlp_hidden_dim,
        "Dropout":            config.dropout,
        "Bias":               config.bias,
        "Tie weights":        config.tie_weights,
        "Activation":         config.activation,
        "Est. total params":  f"{estimate_full_parameter_count(config):,}",
    }


def get_attention_summary(config: LocalForgeConfig) -> dict[str, Any]:
    """Return a summary of the attention configuration.

    Args:
        config: Validated ``LocalForgeConfig``.

    Returns:
        dict: Display-ready key/value pairs for the attention module.
    """
    ensure_torch_available()
    sdpa_available = hasattr(F, "scaled_dot_product_attention")
    resolved = resolve_attention_backend(config)

    return {
        "Attention Backend":        resolved,
        "Heads":                    config.n_head,
        "Embedding Size":           config.n_embd,
        "Head Dimension":           config.head_dim,
        "Block Size":               config.block_size,
        "Dropout":                  config.dropout,
        "Bias":                     config.bias,
        "SDPA Available":           sdpa_available,
        "SDPA Enabled":             config.use_scaled_dot_product_attention,
        "Manual Fallback Enabled":  config.use_manual_attention_fallback,
        "Est. Attention Params":    f"{estimate_attention_parameter_count(config):,}",
    }


# ---------------------------------------------------------------------------
# Config check (Step 9 entry point)
# ---------------------------------------------------------------------------


def run_model_config_check() -> dict[str, Any]:
    """Load and validate the model config; print a formatted summary.

    Returns:
        dict: Summary including config values and parameter estimate.

    Raises:
        ValidationError: If the config is invalid.
    """
    safe_print_step("model", "Model Configuration Check")

    config = load_local_forge_config()

    # Model config summary
    cfg_summary = get_model_config_summary(config)
    print_config_table("Model Configuration", cfg_summary)

    # Parameter range check
    param_warnings = check_parameter_range(config)
    if param_warnings:
        for w in param_warnings:
            print_warning(w)
    else:
        total = estimate_full_parameter_count(config)
        print_info(
            f"Estimated parameter count: {total:,}  "
            f"(within [{config.min_parameter_count:,}, {config.max_parameter_count:,}])"
        )

    # Attention summary (if torch available)
    try:
        ensure_torch_available()
        attn_summary = get_attention_summary(config)
        print_config_table("Attention Configuration", attn_summary)
        mlp_summary = get_mlp_summary(config)
        print_config_table("MLP Configuration", mlp_summary)
        block_summary = get_block_summary(config)
        print_config_table("Transformer Block Configuration", block_summary)
        full_summary = get_full_model_summary(config)
        print_config_table("Full Model Architecture", full_summary)
    except (ValidationError, Exception) as exc:
        print_warning(f"Attention/block summary unavailable: {exc}")

    print_success("Model configuration is valid.")

    return {
        "vocab_size":             config.vocab_size,
        "block_size":             config.block_size,
        "n_layer":                config.n_layer,
        "n_head":                 config.n_head,
        "n_embd":                 config.n_embd,
        "estimated_total_params": estimate_full_parameter_count(config),
        "attention_backend":      config.attention_backend,
    }


# ---------------------------------------------------------------------------
# Attention smoke test (Step 10 entry point)
# ---------------------------------------------------------------------------


def run_attention_smoke_test(
    batch_size: int = 2,
    seq_len: int | None = None,
) -> dict[str, Any]:
    """Create a CausalSelfAttention, feed it a random tensor, verify output.

    Args:
        batch_size: Number of sequences in the test batch.
        seq_len:    Sequence length (defaults to min(8, block_size)).

    Returns:
        dict: Summary with input/output shapes and pass/fail status.

    Raises:
        ValidationError:  If config or backend is invalid.
        ModelShapeError:  If output shape does not match input shape.
    """
    safe_print_step("model", "Causal Self-Attention Smoke Test")

    ensure_torch_available()

    config = load_local_forge_config()
    if seq_len is None:
        seq_len = min(8, config.block_size)

    resolved_backend = resolve_attention_backend(config)

    # Build module
    attention = CausalSelfAttention(config)
    attention.eval()

    # Dummy input
    # x: [B, T, C]
    x = torch.randn(batch_size, seq_len, config.n_embd)

    with torch.no_grad():
        y = attention(x)

    # Correctness checks
    shape_ok   = (y.shape == x.shape)
    no_nan     = not torch.isnan(y).any().item()
    no_inf     = not torch.isinf(y).any().item()
    passed     = shape_ok and no_nan and no_inf

    # Attention summary
    attn_summary = get_attention_summary(config)
    print_config_table("Attention Configuration", attn_summary)

    # Smoke test results
    print_config_table(
        "Smoke Test Results",
        {
            "Input shape":   str(tuple(x.shape)),
            "Output shape":  str(tuple(y.shape)),
            "Shape match":   shape_ok,
            "Backend":       resolved_backend,
            "Contains NaN":  not no_nan,
            "Contains Inf":  not no_inf,
            "Status":        "PASSED" if passed else "FAILED",
        },
    )

    if passed:
        print_success("Causal self-attention smoke test passed.")
    else:
        raise ModelShapeError(
            "Causal self-attention smoke test FAILED. "
            f"Input: {tuple(x.shape)}, Output: {tuple(y.shape)}, "
            f"NaN: {not no_nan}, Inf: {not no_inf}."
        )

    print_warning(
        "Transformer blocks, full model forward pass, logits, "
        "and loss are not implemented yet."
    )

    return {
        "input_shape":                   tuple(x.shape),
        "output_shape":                  tuple(y.shape),
        "backend":                       resolved_backend,
        "passed":                        passed,
        "estimated_attention_parameters": estimate_attention_parameter_count(config),
    }


# ---------------------------------------------------------------------------
# Shared block shape validation helper (Step 11)
# ---------------------------------------------------------------------------


def validate_block_input_shape(
    x,
    config: LocalForgeConfig,
    module_name: str = "TransformerBlock",
) -> tuple[int, int, int]:
    """Validate that a tensor has the expected [B, T, C] shape for a block.

    This helper is shared by MLP, TransformerBlock, and the future full model.

    Args:
        x:           Input tensor (expected ndim == 3).
        config:      Validated ``LocalForgeConfig``.
        module_name: Name used in error messages (for clarity).

    Returns:
        tuple[int, int, int]: ``(B, T, C)``

    Raises:
        ModelShapeError: On any dimension mismatch.
    """
    if not hasattr(x, "ndim"):
        raise ModelShapeError(
            f"{module_name}: input has no 'ndim' attribute — "
            "expected a PyTorch tensor."
        )
    if x.ndim != 3:
        raise ModelShapeError(
            f"{module_name} expected x shape [B, T, C], "
            f"but received shape {tuple(x.shape)}."
        )
    B, T, C = x.shape
    if B <= 0:
        raise ModelShapeError(
            f"{module_name}: batch size B must be > 0, got {B}."
        )
    if T <= 0:
        raise ModelShapeError(
            f"{module_name}: sequence length T must be > 0, got {T}."
        )
    if C != config.n_embd:
        raise ModelShapeError(
            f"{module_name} expected C={config.n_embd} from config.n_embd, "
            f"but received C={C}.  Input shape: {tuple(x.shape)}."
        )
    if T > config.block_size:
        raise ModelShapeError(
            f"{module_name} received T={T}, "
            f"but config.block_size={config.block_size}.  "
            "Shorten the sequence or increase block_size."
        )
    return B, T, C


# ---------------------------------------------------------------------------
# MLP (Step 11)
# ---------------------------------------------------------------------------


class MLP(nn.Module):  # type: ignore[misc]
    """Position-wise feed-forward MLP used inside each Transformer block.

    Architecture::

        Linear(n_embd  →  mlp_ratio * n_embd)
        GELU
        Linear(mlp_ratio * n_embd  →  n_embd)
        Dropout

    The MLP does not include the residual connection — that belongs to
    ``TransformerBlock``.

    Input / output shape: ``[B, T, C]`` where ``C == config.n_embd``.

    Args:
        config: Validated ``LocalForgeConfig``.
    """

    def __init__(self, config: LocalForgeConfig) -> None:
        ensure_torch_available()
        super().__init__()

        if config.activation != "gelu":
            raise ValidationError(
                f"MLP: only 'gelu' activation is supported in Step 11, "
                f"got '{config.activation}'.  Other activations will be "
                "added in a later step."
            )
        if config.mlp_ratio <= 0:
            raise ValidationError(
                f"MLP: mlp_ratio must be > 0, got {config.mlp_ratio}."
            )

        self.config      = config
        self.n_embd      = config.n_embd
        self.hidden_size = config.mlp_ratio * config.n_embd
        self.dropout_p   = config.dropout

        if self.hidden_size <= self.n_embd:
            raise ValidationError(
                f"MLP: hidden_size ({self.hidden_size}) must be > "
                f"n_embd ({self.n_embd}).  Check mlp_ratio."
            )

        # ── Layers ────────────────────────────────────────────────────
        self.c_fc   = nn.Linear(config.n_embd, self.hidden_size, bias=config.bias)
        self.gelu   = nn.GELU()
        self.c_proj = nn.Linear(self.hidden_size, config.n_embd, bias=config.bias)
        self.dropout = nn.Dropout(config.dropout)

    def forward(self, x):
        """Apply the MLP to every token position independently.

        Args:
            x: Input tensor of shape ``[B, T, C]``.

        Returns:
            Tensor: Output of shape ``[B, T, C]``.
        """
        # ── Input validation ──────────────────────────────────────────
        # x: [B, T, C]
        B, T, C = validate_block_input_shape(x, self.config, module_name="MLP")

        # ── First projection ──────────────────────────────────────────
        # x:          [B, T, C]
        # mlp hidden: [B, T, mlp_ratio * C]
        hidden = self.c_fc(x)
        assert hidden.shape == (B, T, self.hidden_size), (
            f"MLP c_fc output shape {tuple(hidden.shape)} != "
            f"expected {(B, T, self.hidden_size)}"
        )

        # ── Activation ────────────────────────────────────────────────
        hidden = self.gelu(hidden)

        # ── Second projection ─────────────────────────────────────────
        # mlp output before dropout: [B, T, C]
        out = self.c_proj(hidden)
        assert out.shape == (B, T, C), (
            f"MLP c_proj output shape {tuple(out.shape)} != "
            f"expected {(B, T, C)}"
        )

        # ── Dropout ───────────────────────────────────────────────────
        out = self.dropout(out)

        # ── Final shape check ─────────────────────────────────────────
        if config_shape_assertions_enabled(self.config):
            if out.shape != x.shape:
                raise ModelShapeError(
                    f"MLP output shape {tuple(out.shape)} does not match "
                    f"input shape {tuple(x.shape)}."
                )

        # out: [B, T, C]
        return out


# ---------------------------------------------------------------------------
# TransformerBlock (Step 11)
# ---------------------------------------------------------------------------


class TransformerBlock(nn.Module):  # type: ignore[misc]
    """Single decoder-only Transformer block (pre-LayerNorm formulation).

    Architecture::

        x = x + Attention(LayerNorm1(x))
        x = x + MLP(LayerNorm2(x))

    Pre-normalization is more stable during training than post-normalization
    and is used by modern language models.

    Input / output shape: ``[B, T, C]`` — shape is preserved so blocks
    can be stacked cleanly in the future full model.

    Args:
        config: Validated ``LocalForgeConfig``.
    """

    def __init__(self, config: LocalForgeConfig) -> None:
        ensure_torch_available()
        super().__init__()

        self.config = config

        # ── Sub-modules ───────────────────────────────────────────────
        self.ln_1  = nn.LayerNorm(
            config.n_embd, eps=config.layer_norm_eps, elementwise_affine=True
        )
        self.attn  = CausalSelfAttention(config)
        self.ln_2  = nn.LayerNorm(
            config.n_embd, eps=config.layer_norm_eps, elementwise_affine=True
        )
        self.mlp   = MLP(config)

    def forward(self, x):
        """Apply one Transformer block to the input.

        Uses pre-layer normalization and two residual connections.

        Args:
            x: Input tensor of shape ``[B, T, C]``.

        Returns:
            Tensor: Output of shape ``[B, T, C]``.
        """
        # ── Input validation ──────────────────────────────────────────
        # x: [B, T, C]
        B, T, C = validate_block_input_shape(
            x, self.config, module_name="TransformerBlock"
        )

        # ── Attention sub-layer (pre-LN) ──────────────────────────────
        # after ln_1: [B, T, C]
        ln1_out = self.ln_1(x)
        assert ln1_out.shape == (B, T, C), (
            f"TransformerBlock ln_1 output {tuple(ln1_out.shape)} != {(B, T, C)}"
        )

        # attention output: [B, T, C]
        attn_out = self.attn(ln1_out)
        assert attn_out.shape == (B, T, C), (
            f"TransformerBlock attention output {tuple(attn_out.shape)} != {(B, T, C)}"
        )

        # after attention residual: [B, T, C]
        x = x + attn_out
        assert x.shape == (B, T, C), (
            f"TransformerBlock after attn residual {tuple(x.shape)} != {(B, T, C)}"
        )

        # ── MLP sub-layer (pre-LN) ────────────────────────────────────
        # after ln_2: [B, T, C]
        ln2_out = self.ln_2(x)
        assert ln2_out.shape == (B, T, C), (
            f"TransformerBlock ln_2 output {tuple(ln2_out.shape)} != {(B, T, C)}"
        )

        # mlp output: [B, T, C]
        mlp_out = self.mlp(ln2_out)
        assert mlp_out.shape == (B, T, C), (
            f"TransformerBlock mlp output {tuple(mlp_out.shape)} != {(B, T, C)}"
        )

        # after mlp residual: [B, T, C]
        x = x + mlp_out

        # ── Final shape assertion ─────────────────────────────────────
        if config_shape_assertions_enabled(self.config):
            if x.shape != (B, T, C):
                raise ModelShapeError(
                    f"TransformerBlock final output shape {tuple(x.shape)} "
                    f"does not match expected {(B, T, C)}."
                )

        # x: [B, T, C]
        return x


# ---------------------------------------------------------------------------
# Parameter count helpers (Step 11)
# ---------------------------------------------------------------------------


def estimate_mlp_parameter_count(config: LocalForgeConfig) -> int:
    """Estimate the parameter count of one MLP block.

    Args:
        config: Validated ``LocalForgeConfig``.

    Returns:
        int: Approximate MLP parameter count.
    """
    C = config.n_embd
    H = config.mlp_ratio * C
    total = C * H   # c_fc weight
    total += H * C  # c_proj weight
    if config.bias:
        total += H  # c_fc bias
        total += C  # c_proj bias
    return total


def estimate_layernorm_parameter_count(
    config: LocalForgeConfig,
    number_of_layernorms: int = 2,
) -> int:
    """Estimate parameters contributed by LayerNorm layers in a block.

    Each LayerNorm has ``scale`` and ``bias`` parameters of size ``n_embd``.

    Args:
        config:               Validated ``LocalForgeConfig``.
        number_of_layernorms: Number of LayerNorm layers to count.

    Returns:
        int: Total LayerNorm parameter count.
    """
    return number_of_layernorms * 2 * config.n_embd


def estimate_block_parameter_count(config: LocalForgeConfig) -> int:
    """Estimate total parameters in one TransformerBlock.

    Includes: CausalSelfAttention + MLP + two LayerNorms.

    Args:
        config: Validated ``LocalForgeConfig``.

    Returns:
        int: Approximate single-block parameter count.
    """
    return (
        estimate_attention_parameter_count(config)
        + estimate_mlp_parameter_count(config)
        + estimate_layernorm_parameter_count(config, number_of_layernorms=2)
    )


def estimate_all_blocks_parameter_count(config: LocalForgeConfig) -> int:
    """Estimate total parameters across all Transformer blocks.

    Args:
        config: Validated ``LocalForgeConfig``.

    Returns:
        int: ``n_layer * estimate_block_parameter_count(config)``.
    """
    return config.n_layer * estimate_block_parameter_count(config)


# ---------------------------------------------------------------------------
# Summary helpers (Step 11)
# ---------------------------------------------------------------------------


def format_parameter_count(count: int) -> str:
    """Format a parameter count as a human-readable string.

    Args:
        count: Raw integer count.

    Returns:
        str: E.g. ``"25.3M"`` or ``"512K"``.
    """
    if count >= 1_000_000:
        return f"{count / 1_000_000:.1f}M"
    if count >= 1_000:
        return f"{count / 1_000:.1f}K"
    return str(count)


def get_mlp_summary(config: LocalForgeConfig) -> dict[str, Any]:
    """Return a human-readable summary of one MLP module.

    Args:
        config: Validated ``LocalForgeConfig``.

    Returns:
        dict: Display-ready key/value pairs.
    """
    mlp_params = estimate_mlp_parameter_count(config)
    return {
        "Embedding Size":         config.n_embd,
        "MLP Ratio":              config.mlp_ratio,
        "Hidden Size":            config.mlp_hidden_dim,
        "Activation":             config.activation,
        "Dropout":                config.dropout,
        "Bias":                   config.bias,
        "Est. MLP Parameters":    format_parameter_count(mlp_params),
    }


def get_block_summary(config: LocalForgeConfig) -> dict[str, Any]:
    """Return a human-readable summary of one TransformerBlock.

    Args:
        config: Validated ``LocalForgeConfig``.

    Returns:
        dict: Display-ready key/value pairs.
    """
    ensure_torch_available()
    attn_params  = estimate_attention_parameter_count(config)
    mlp_params   = estimate_mlp_parameter_count(config)
    ln_params    = estimate_layernorm_parameter_count(config, 2)
    block_params = estimate_block_parameter_count(config)
    all_params   = estimate_all_blocks_parameter_count(config)

    return {
        "Block Type":                      "Pre-LN Transformer Decoder Block",
        "LayerNorm Style":                 "Pre-LayerNorm",
        "Attention Module":                "CausalSelfAttention",
        "MLP Module":                      "Linear → GELU → Linear → Dropout",
        "Residual Connections":            "attention residual + mlp residual",
        "Block Input Shape":               "[B, T, n_embd]",
        "Block Output Shape":              "[B, T, n_embd]",
        "Est. Attention Parameters":       format_parameter_count(attn_params),
        "Est. MLP Parameters":             format_parameter_count(mlp_params),
        "Est. LayerNorm Parameters":       format_parameter_count(ln_params),
        "Est. Single Block Parameters":    format_parameter_count(block_params),
        "Number of Blocks Planned":        config.n_layer,
        "Est. All Blocks Parameters":      format_parameter_count(all_params),
    }


# ---------------------------------------------------------------------------
# MLP smoke test (Step 11)
# ---------------------------------------------------------------------------


def run_mlp_smoke_test(
    batch_size: int = 2,
    seq_len: int | None = None,
) -> dict[str, Any]:
    """Build an MLP, feed it a random tensor, and verify the output.

    Args:
        batch_size: Number of sequences in the test batch.
        seq_len:    Sequence length (defaults to ``min(8, block_size)``).

    Returns:
        dict: Summary with input/output shapes and pass/fail status.
    """
    safe_print_step("model", "MLP Smoke Test")

    ensure_torch_available()
    config  = load_local_forge_config()
    seq_len = seq_len if seq_len is not None else min(8, config.block_size)

    mlp = MLP(config)
    mlp.eval()

    # x: [B, T, C]
    x = torch.randn(batch_size, seq_len, config.n_embd)

    with torch.no_grad():
        y = mlp(x)

    shape_ok = (y.shape == x.shape)
    no_nan   = not torch.isnan(y).any().item()
    no_inf   = not torch.isinf(y).any().item()
    passed   = shape_ok and no_nan and no_inf

    mlp_summary = get_mlp_summary(config)
    print_config_table("MLP Configuration", mlp_summary)

    print_config_table(
        "MLP Smoke Test Results",
        {
            "Input shape":   str(tuple(x.shape)),
            "Output shape":  str(tuple(y.shape)),
            "Hidden size":   config.mlp_hidden_dim,
            "Activation":    config.activation,
            "Contains NaN":  not no_nan,
            "Contains Inf":  not no_inf,
            "Status":        "PASSED" if passed else "FAILED",
        },
    )

    if passed:
        print_success("MLP smoke test passed.")
    else:
        raise ModelShapeError(
            f"MLP smoke test FAILED.  "
            f"Input: {tuple(x.shape)}, Output: {tuple(y.shape)}, "
            f"NaN: {not no_nan}, Inf: {not no_inf}."
        )

    return {
        "input_shape":               tuple(x.shape),
        "output_shape":              tuple(y.shape),
        "hidden_size":               config.mlp_hidden_dim,
        "passed":                    passed,
        "estimated_mlp_parameters":  estimate_mlp_parameter_count(config),
    }


# ---------------------------------------------------------------------------
# Transformer block smoke test (Step 11)
# ---------------------------------------------------------------------------


def run_block_smoke_test(
    batch_size: int = 2,
    seq_len: int | None = None,
) -> dict[str, Any]:
    """Build a TransformerBlock, feed it a random tensor, verify the output.

    Args:
        batch_size: Number of sequences in the test batch.
        seq_len:    Sequence length (defaults to ``min(8, block_size)``).

    Returns:
        dict: Summary with input/output shapes and pass/fail status.
    """
    safe_print_step("model", "Transformer Block Smoke Test")

    ensure_torch_available()
    config  = load_local_forge_config()
    seq_len = seq_len if seq_len is not None else min(8, config.block_size)

    resolved_backend = resolve_attention_backend(config)

    block = TransformerBlock(config)
    block.eval()

    # x: [B, T, C]
    x = torch.randn(batch_size, seq_len, config.n_embd)

    with torch.no_grad():
        y = block(x)

    shape_ok = (y.shape == x.shape)
    no_nan   = not torch.isnan(y).any().item()
    no_inf   = not torch.isinf(y).any().item()
    passed   = shape_ok and no_nan and no_inf

    block_summary = get_block_summary(config)
    print_config_table("Transformer Block Configuration", block_summary)

    print_config_table(
        "Block Smoke Test Results",
        {
            "Input shape":       str(tuple(x.shape)),
            "Output shape":      str(tuple(y.shape)),
            "Attention backend": resolved_backend,
            "Block type":        "Pre-LN Decoder Block",
            "Contains NaN":      not no_nan,
            "Contains Inf":      not no_inf,
            "Status":            "PASSED" if passed else "FAILED",
        },
    )

    if passed:
        print_success("Transformer block smoke test passed.")
    else:
        raise ModelShapeError(
            f"Transformer block smoke test FAILED.  "
            f"Input: {tuple(x.shape)}, Output: {tuple(y.shape)}, "
            f"NaN: {not no_nan}, Inf: {not no_inf}."
        )

    print_warning(
        "Full model class, token embeddings, positional embeddings, "
        "logits, and loss are not implemented yet."
    )

    return {
        "input_shape":                    tuple(x.shape),
        "output_shape":                   tuple(y.shape),
        "attention_backend":              resolved_backend,
        "passed":                         passed,
        "estimated_single_block_params":  estimate_block_parameter_count(config),
        "estimated_all_blocks_params":    estimate_all_blocks_parameter_count(config),
    }


# ---------------------------------------------------------------------------
# Token ID tensor validation helper (Step 12)
# ---------------------------------------------------------------------------


def validate_token_id_tensor(
    tensor,
    *,
    config: LocalForgeConfig,
    tensor_name: str,
    expected_shape: tuple[int, int] | None = None,
) -> tuple[int, int]:
    """Validate a 2-D integer tensor of token IDs.

    Args:
        tensor:         PyTorch tensor expected to hold token IDs.
        config:         Validated ``LocalForgeConfig``.
        tensor_name:    Label used in error messages (e.g. ``"idx"``).
        expected_shape: If provided, verify the tensor has exactly this shape.

    Returns:
        tuple[int, int]: ``(B, T)``

    Raises:
        ModelShapeError: On any shape, dtype, or token ID range issue.
    """
    ensure_torch_available()

    if not hasattr(tensor, "ndim"):
        raise ModelShapeError(
            f"{tensor_name} has no 'ndim' attribute — expected a PyTorch tensor."
        )
    if tensor.ndim != 2:
        raise ModelShapeError(
            f"{tensor_name} expected shape [B, T], "
            f"but received shape {tuple(tensor.shape)}."
        )

    B, T = tensor.shape

    if B <= 0:
        raise ModelShapeError(f"{tensor_name}: batch size B must be > 0, got {B}.")
    if T <= 0:
        raise ModelShapeError(
            f"{tensor_name}: sequence length T must be > 0, got {T}."
        )
    if T > config.block_size:
        raise ModelShapeError(
            f"{tensor_name}: sequence length T={T} exceeds "
            f"config.block_size={config.block_size}."
        )

    if expected_shape is not None and tuple(tensor.shape) != expected_shape:
        raise ModelShapeError(
            f"{tensor_name} shape must match expected {expected_shape}. "
            f"Got {tuple(tensor.shape)}."
        )

    # Reject floating-point dtype
    if tensor.is_floating_point():
        raise ModelShapeError(
            f"{tensor_name} must be an integer tensor, "
            f"but got dtype {tensor.dtype}."
        )

    # Token ID range check
    min_id = int(tensor.min())
    max_id = int(tensor.max())
    if min_id < 0:
        raise ModelShapeError(
            f"{tensor_name} contains negative token id {min_id}. "
            "Token IDs must be >= 0."
        )
    if max_id >= config.vocab_size:
        raise ModelShapeError(
            f"{tensor_name} contains token id {max_id}, "
            f"but vocab_size is {config.vocab_size}. "
            "All token IDs must be < vocab_size."
        )

    return B, T


# ---------------------------------------------------------------------------
# Exact parameter count helpers (Step 12)
# ---------------------------------------------------------------------------


def count_trainable_parameters(model) -> int:
    """Return the exact count of trainable (grad-enabled) parameters.

    Args:
        model: A PyTorch ``nn.Module``.

    Returns:
        int: Sum of ``p.numel()`` for all ``p.requires_grad`` parameters.
    """
    ensure_torch_available()
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def count_all_parameters(model) -> int:
    """Return the total parameter count including frozen parameters.

    Args:
        model: A PyTorch ``nn.Module``.

    Returns:
        int: Sum of ``p.numel()`` for all parameters.
    """
    ensure_torch_available()
    return sum(p.numel() for p in model.parameters())


def get_exact_parameter_summary(
    model,
    config: LocalForgeConfig,
) -> dict[str, Any]:
    """Return an exact parameter count summary from the live model object.

    Args:
        model:  A ``LocalForgeSLM`` instance.
        config: The model's ``LocalForgeConfig``.

    Returns:
        dict: Display-ready summary including exact + estimated counts.
    """
    ensure_torch_available()

    trainable = count_trainable_parameters(model)
    total     = count_all_parameters(model)
    estimated = estimate_full_parameter_count(config)
    warnings  = check_parameter_range(config)

    return {
        "Exact Trainable Parameters":     format_parameter_count(trainable),
        "Exact Trainable Parameters Raw": trainable,
        "All Parameters":                 format_parameter_count(total),
        "All Parameters Raw":             total,
        "Estimated Parameters":           format_parameter_count(estimated),
        "Estimated Parameters Raw":       estimated,
        "Inside Allowed Range":           len(warnings) == 0,
        "Range Message":                  warnings[0] if warnings else "Within range",
        "Tie Weights":                    config.tie_weights,
        "Note": (
            "Exact count from model.parameters(). "
            "Tie weights reduces count by vocab_size * n_embd."
            if config.tie_weights
            else "Exact count from model.parameters()."
        ),
    }


# ---------------------------------------------------------------------------
# LocalForgeSLM — full decoder-only Small Language Model (Step 12)
# ---------------------------------------------------------------------------


class LocalForgeSLM(nn.Module):  # type: ignore[misc]
    """Full decoder-only Transformer language model (NanoText-Core).

    Architecture (in forward order)::

        token_embedding(idx)          [B, T, C]
        + position_embedding(pos)     [B, T, C]
        → Dropout
        → n_layer × TransformerBlock  [B, T, C]
        → LayerNorm (final)           [B, T, C]
        → lm_head (Linear)            [B, T, vocab_size]
        → (optional) cross-entropy loss  scalar

    Optionally ties token embedding weights to the LM head for parameter
    efficiency (``config.tie_weights = True``).

    Args:
        config: Validated ``LocalForgeConfig``.
    """

    def __init__(self, config: LocalForgeConfig) -> None:
        ensure_torch_available()
        super().__init__()

        self.config     = config
        self.vocab_size = config.vocab_size
        self.block_size = config.block_size
        self.n_embd     = config.n_embd

        # ── Embedding layers ──────────────────────────────────────────
        self.token_embedding    = nn.Embedding(config.vocab_size, config.n_embd)
        self.position_embedding = nn.Embedding(config.block_size, config.n_embd)

        # ── Regularisation ────────────────────────────────────────────
        self.drop = nn.Dropout(config.dropout)

        # ── Transformer block stack ───────────────────────────────────
        self.blocks = nn.ModuleList(
            [TransformerBlock(config) for _ in range(config.n_layer)]
        )

        # ── Final LayerNorm ───────────────────────────────────────────
        self.ln_f = nn.LayerNorm(
            config.n_embd, eps=config.layer_norm_eps, elementwise_affine=True
        )

        # ── Language modeling head (no bias — common in GPT-style LMs) ─
        self.lm_head = nn.Linear(config.n_embd, config.vocab_size, bias=False)

        # ── Weight tying ──────────────────────────────────────────────
        if config.tie_weights:
            # Share weights between token embedding and LM head.
            # This reduces parameter count by vocab_size * n_embd.
            self.lm_head.weight = self.token_embedding.weight

        # ── Weight initialisation ─────────────────────────────────────
        self.apply(self._init_weights)

    # ------------------------------------------------------------------
    # Weight initialisation
    # ------------------------------------------------------------------

    def _init_weights(self, module) -> None:
        """Initialise weights from scratch (no pretrained weights).

        Applies a standard normal initialisation to Linear and Embedding
        layers, and resets LayerNorm to identity.
        """
        if isinstance(module, nn.Linear):
            nn.init.normal_(
                module.weight, mean=0.0, std=self.config.initializer_range
            )
            if module.bias is not None:
                nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            nn.init.normal_(
                module.weight, mean=0.0, std=self.config.initializer_range
            )
        elif isinstance(module, nn.LayerNorm):
            if module.bias is not None:
                nn.init.zeros_(module.bias)
            if module.weight is not None:
                nn.init.ones_(module.weight)

    # ------------------------------------------------------------------
    # Context cropping helper (for future inference — no sampling here)
    # ------------------------------------------------------------------

    def crop_context(self, idx):
        """Crop a token ID sequence to fit within block_size.

        Used by future inference code to prevent context overflow.
        Does NOT generate tokens — call the training-ready ``forward``
        for that.

        Args:
            idx: Integer tensor of shape ``[B, T]`` or ``[T]``.

        Returns:
            Tensor: ``idx[:, -block_size:]`` if ``T > block_size``,
                    else ``idx`` unchanged.
        """
        if idx.shape[-1] > self.block_size:
            return idx[:, -self.block_size:]
        return idx

    # ------------------------------------------------------------------
    # Forward pass
    # ------------------------------------------------------------------

    def forward(self, idx, targets=None):
        """Run a full forward pass and optionally compute next-token loss.

        Args:
            idx:     Integer tensor of token IDs, shape ``[B, T]``.
            targets: Optional integer tensor of next-token targets,
                     shape ``[B, T]``.  When provided, cross-entropy loss
                     is returned alongside logits.

        Returns:
            tuple: ``(logits, loss)``
                - ``logits``: Float tensor ``[B, T, vocab_size]``.
                - ``loss``:   Scalar tensor (cross-entropy) if targets
                              were supplied, else ``None``.
        """
        ensure_torch_available()

        # ── Validate input ────────────────────────────────────────────
        # idx: [B, T]
        idx  = idx.long()
        B, T = validate_token_id_tensor(idx, config=self.config, tensor_name="idx")

        # ── Validate targets if provided ──────────────────────────────
        if targets is not None:
            # targets: [B, T]
            targets = targets.long()
            validate_token_id_tensor(
                targets,
                config=self.config,
                tensor_name="targets",
                expected_shape=(B, T),
            )

        # ── Position IDs ──────────────────────────────────────────────
        # pos: [T]
        pos = torch.arange(0, T, dtype=torch.long, device=idx.device)

        # ── Embeddings ────────────────────────────────────────────────
        # idx: [B, T]
        # tok_emb: [B, T, C]
        tok_emb = self.token_embedding(idx)

        # pos_emb: [T, C]
        pos_emb = self.position_embedding(pos)

        # x after embedding sum: [B, T, C]
        x = tok_emb + pos_emb
        x = self.drop(x)

        assert x.shape == (B, T, self.config.n_embd), (
            f"Embedding output shape {tuple(x.shape)} != {(B, T, self.config.n_embd)}"
        )

        # ── Transformer blocks ────────────────────────────────────────
        for block in self.blocks:
            x = block(x)
        # x after Transformer blocks: [B, T, C]

        assert x.shape == (B, T, self.config.n_embd), (
            f"Block stack output shape {tuple(x.shape)} != {(B, T, self.config.n_embd)}"
        )

        # ── Final LayerNorm ───────────────────────────────────────────
        # x after final LayerNorm: [B, T, C]
        x = self.ln_f(x)

        assert x.shape == (B, T, self.config.n_embd), (
            f"Final LayerNorm output shape {tuple(x.shape)} != "
            f"{(B, T, self.config.n_embd)}"
        )

        # ── Language modeling head ────────────────────────────────────
        # logits: [B, T, vocab_size]
        logits = self.lm_head(x)

        if logits.shape != (B, T, self.config.vocab_size):
            raise ModelShapeError(
                f"LM head output shape {tuple(logits.shape)} != "
                f"{(B, T, self.config.vocab_size)}."
            )

        # ── Loss ──────────────────────────────────────────────────────
        if targets is not None:
            # logits_flat: [B * T, vocab_size]
            logits_flat = logits.view(B * T, self.config.vocab_size)

            # targets_flat: [B * T]
            targets_flat = targets.view(B * T)

            loss = F.cross_entropy(logits_flat, targets_flat)

            # Validate loss is a finite scalar
            assert loss.ndim == 0, (
                f"Loss should be a scalar (0-D tensor), got ndim={loss.ndim}"
            )
            if not torch.isfinite(loss):
                raise ModelShapeError(
                    f"Loss is not finite: {loss.item()}. "
                    "Check token ID ranges and model dimensions."
                )
        else:
            loss = None

        return logits, loss


# ---------------------------------------------------------------------------
# Full model summary helpers (Step 12)
# ---------------------------------------------------------------------------


def get_full_model_summary(config: LocalForgeConfig) -> dict[str, Any]:
    """Return a human-readable summary of the full LocalForgeSLM architecture.

    Args:
        config: Validated ``LocalForgeConfig``.

    Returns:
        dict: Display-ready key/value pairs.
    """
    return {
        "Model Class":         "LocalForgeSLM",
        "Architecture":        "Decoder-only Transformer",
        "Vocabulary Size":     config.vocab_size,
        "Context Length":      config.block_size,
        "Layers":              config.n_layer,
        "Attention Heads":     config.n_head,
        "Embedding Size":      config.n_embd,
        "Head Dimension":      config.head_dim,
        "MLP Ratio":           config.mlp_ratio,
        "Token Embedding":     f"nn.Embedding({config.vocab_size}, {config.n_embd})",
        "Position Embedding":  f"nn.Embedding({config.block_size}, {config.n_embd})",
        "Blocks":              f"{config.n_layer} × TransformerBlock",
        "Final LayerNorm":     f"nn.LayerNorm({config.n_embd})",
        "LM Head":             f"nn.Linear({config.n_embd}, {config.vocab_size}, bias=False)",
        "Tie Weights":         config.tie_weights,
        "Dropout":             config.dropout,
        "Output Shape":        "[B, T, vocab_size]",
        "Loss Function":       "CrossEntropyLoss over next-token targets",
    }


def build_model_from_config() -> "LocalForgeSLM":
    """Load the config and build a fresh LocalForgeSLM instance.

    Does NOT move the model to a GPU — training code handles device placement.

    Returns:
        LocalForgeSLM: Randomly initialised model on CPU.
    """
    config = load_local_forge_config()
    ensure_torch_available()
    return LocalForgeSLM(config)


# ---------------------------------------------------------------------------
# Full model smoke test (Step 12)
# ---------------------------------------------------------------------------


def run_full_model_smoke_test(
    batch_size: int = 2,
    seq_len: int | None = None,
) -> dict[str, Any]:
    """Build the full model, run a forward pass with synthetic data, verify outputs.

    Args:
        batch_size: Number of sequences in the test batch.
        seq_len:    Sequence length (defaults to ``min(8, block_size)``).

    Returns:
        dict: Summary with shapes, loss, parameter count, and pass/fail.
    """
    safe_print_step("model", "Full LocalForgeSLM Smoke Test")

    ensure_torch_available()
    config  = load_local_forge_config()
    seq_len = seq_len if seq_len is not None else min(8, config.block_size)

    model = LocalForgeSLM(config)
    model.eval()

    # Synthetic integer inputs (no dataset required)
    # idx: [B, T]
    idx = torch.randint(
        low=0,
        high=config.vocab_size,
        size=(batch_size, seq_len),
        dtype=torch.long,
    )
    # targets: [B, T]
    targets = torch.randint(
        low=0,
        high=config.vocab_size,
        size=(batch_size, seq_len),
        dtype=torch.long,
    )

    with torch.no_grad():
        logits, loss = model(idx, targets)

    # ── Validate outputs ──────────────────────────────────────────────
    expected_logits_shape = (batch_size, seq_len, config.vocab_size)
    shape_ok   = (logits.shape == expected_logits_shape)
    loss_ok    = (loss is not None and loss.ndim == 0 and torch.isfinite(loss))
    no_nan     = not torch.isnan(logits).any().item()
    no_inf     = not torch.isinf(logits).any().item()
    passed     = shape_ok and loss_ok and no_nan and no_inf

    # ── Parameter summary ─────────────────────────────────────────────
    param_summary = get_exact_parameter_summary(model, config)

    # ── Display tables ────────────────────────────────────────────────
    print_config_table("Full Model Architecture", get_full_model_summary(config))
    print_config_table("Exact Parameter Count", param_summary)
    print_config_table(
        "Full Model Smoke Test Results",
        {
            "Input shape":          str(tuple(idx.shape)),
            "Target shape":         str(tuple(targets.shape)),
            "Logits shape":         str(tuple(logits.shape)),
            "Expected logits shape": str(expected_logits_shape),
            "Loss value":           f"{loss.item():.4f}" if loss_ok else "INVALID",
            "Loss is finite":       loss_ok,
            "Contains NaN":         not no_nan,
            "Contains Inf":         not no_inf,
            "Status":               "PASSED" if passed else "FAILED",
        },
    )

    if passed:
        print_success("Full LocalForgeSLM smoke test passed.")
    else:
        raise ModelShapeError(
            f"Full model smoke test FAILED.  "
            f"Logits: {tuple(logits.shape)}, "
            f"Expected: {expected_logits_shape}, "
            f"NaN: {not no_nan}, Inf: {not no_inf}, "
            f"Loss OK: {loss_ok}."
        )

    print_warning(
        "Training, checkpointing, and inference sampling are not implemented yet. "
        "They begin in Phase 4 and Phase 5."
    )

    return {
        "input_shape":              tuple(idx.shape),
        "target_shape":             tuple(targets.shape),
        "logits_shape":             tuple(logits.shape),
        "loss":                     loss.item() if loss_ok else None,
        "exact_trainable_parameters": count_trainable_parameters(model),
        "passed":                   passed,
    }


# ---------------------------------------------------------------------------
# Optional dataset batch + model smoke test (Step 12)
# ---------------------------------------------------------------------------


def run_dataset_batch_model_smoke_test() -> dict[str, Any]:
    """Run one real data batch through the full model (optional — requires shards).

    Returns:
        dict: Result summary.  Includes ``skipped: True`` if shards are missing.
    """
    safe_print_step("data", "Dataset Batch + Model Smoke Test")

    ensure_torch_available()

    # ── Check dataset availability ────────────────────────────────────
    try:
        from src.dataset import get_batch
        from src.paths import PROJECT_ROOT

        meta_path = PROJECT_ROOT / "data" / "shards" / "meta.json"
        if not meta_path.is_file():
            print_warning(
                "Dataset batch model smoke test skipped because shards are missing. "
                "Run  python main.py --mode prepare-data  first."
            )
            return {"skipped": True, "reason": "meta.json not found"}
    except ImportError as exc:
        print_warning(f"Dataset batch model smoke test skipped: {exc}")
        return {"skipped": True, "reason": str(exc)}

    config = load_local_forge_config()
    model  = LocalForgeSLM(config)
    model.eval()

    safe_seq = min(8, config.block_size)
    try:
        x, y = get_batch(
            "train",
            batch_size=2,
            block_size=safe_seq,
            device="cpu",
        )
    except Exception as exc:
        print_warning(
            f"Dataset batch model smoke test skipped: could not load batch: {exc}"
        )
        return {"skipped": True, "reason": str(exc)}

    with torch.no_grad():
        logits, loss = model(x, y)

    passed = (
        logits.shape == (x.shape[0], x.shape[1], config.vocab_size)
        and loss is not None
        and torch.isfinite(loss)
    )

    print_config_table(
        "Dataset Batch + Model Results",
        {
            "x shape":      str(tuple(x.shape)),
            "y shape":      str(tuple(y.shape)),
            "Logits shape": str(tuple(logits.shape)),
            "Loss value":   f"{loss.item():.4f}" if loss is not None else "None",
            "Status":       "PASSED" if passed else "FAILED",
        },
    )

    if passed:
        print_success("Dataset batch + model smoke test passed.")
    else:
        print_warning("Dataset batch + model smoke test produced unexpected results.")

    return {
        "skipped":         False,
        "x_shape":         tuple(x.shape),
        "logits_shape":    tuple(logits.shape),
        "loss":            loss.item() if loss is not None else None,
        "passed":          passed,
    }


# ---------------------------------------------------------------------------
# Module entry point
# ---------------------------------------------------------------------------


def main() -> int:
    """Run all model checks and smoke tests. Return exit code."""
    try:
        run_model_config_check()
        run_attention_smoke_test()
        run_mlp_smoke_test()
        run_block_smoke_test()
        run_full_model_smoke_test()
        # Dataset batch test is optional — skip gracefully if shards absent
        result = run_dataset_batch_model_smoke_test()
        if result.get("skipped"):
            print_info(
                "Dataset batch smoke test was skipped (shards not found). "
                "Run  python main.py --mode prepare-data  to generate shards."
            )
        return 0
    except (ValidationError, ModelShapeError) as exc:
        print_error(str(exc))
        return 1
    except Exception as exc:  # noqa: BLE001
        print_error(
            f"Unexpected error: {exc}",
            tip="Run with --debug for the full traceback.",
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
