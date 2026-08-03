"""
ForgeMind Studio — train.py

Phase 4, Steps 13–16: Training Setup, Training Loop, Validation, Checkpoints.

Step 13 — setup: configs, device, AMP, dataset, model, optimizer.
Step 14 — loop:  cosine LR, gradient accumulation, AMP forward, backward,
                 gradient clip, optimizer step, JSONL training logs.
Step 15 — validation: periodic val loss, overfitting warnings, val JSONL logs.
Step 16 — checkpoints: latest/best .pt saving, safetensors export,
                        resume training from checkpoint.

What this module does NOT do (Phase 5+):
  - Inference / text generation   — Phase 5
  - Autoregressive sampling       — Phase 5

Direct module commands:
    python -m src.train                      run full training loop
    python -m src.train --setup-only         run setup check only
    python -m src.train --validate-only      run validation check only
    python -m src.train --resume-check       run resume training check
    python -m src.train --max-iters 2        run N training iterations
    python -m src.train --max-iters 4 --resume  resume and train to iter 4
"""

from __future__ import annotations

import json
import math
import time
from contextlib import nullcontext
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config_loader import load_train_config, load_model_config
from src.paths import PROJECT_ROOT
from src.console import (
    print_config_table,
    print_error,
    print_info,
    print_success,
    print_warning,
    safe_print_step,
)
from src.dataset import get_batch, get_dataset_summary
from src.device import get_default_device_name
from src.errors import DataPipelineError, ModelShapeError, ValidationError
from src.model import (
    LocalForgeConfig,
    LocalForgeSLM,
    count_trainable_parameters,
    format_parameter_count,
    get_exact_parameter_summary,
    load_local_forge_config,
)
from src.seed import set_global_seed

# ---------------------------------------------------------------------------
# Safe PyTorch import
# ---------------------------------------------------------------------------

try:
    import torch
except ImportError:
    torch = None  # type: ignore[assignment]

# ---------------------------------------------------------------------------
# Checkpoint imports (Step 16)
# ---------------------------------------------------------------------------

from src.checkpoint import (
    CheckpointLoadResult,
    build_checkpoint_log_record,
    maybe_resume_training,
    save_training_checkpoint,
)



# ---------------------------------------------------------------------------
# TrainingSetup dataclass
# ---------------------------------------------------------------------------


@dataclass
class TrainingSetup:
    """Snapshot of every resolved training parameter and runtime feature.

    This is populated by :func:`build_training_setup` and passed around
    as a single source-of-truth object.

    Attributes:
        device:                    Resolved compute device string.
        batch_size:                Per-step micro-batch size.
        gradient_accumulation_steps: Accumulation steps before an optimizer step.
        effective_batch_size:      ``batch_size * gradient_accumulation_steps``.
        block_size:                Sequence length (context window).
        vocab_size:                Vocabulary size from shard metadata.
        learning_rate:             Peak learning rate.
        min_learning_rate:         Minimum (final) learning rate.
        weight_decay:              AdamW weight-decay coefficient.
        beta1:                     AdamW beta1.
        beta2:                     AdamW beta2.
        grad_clip:                 Gradient-clipping norm (0 = disabled).
        max_iters:                 Total optimiser steps to train for.
        eval_interval:             Steps between validation evaluations.
        eval_iters:                Batches averaged per validation run.
        use_amp:                   Whether mixed-precision AMP is active.
        amp_dtype:                 AMP dtype string (``"float16"`` / ``"bfloat16"``).
        compile_model:             Whether torch.compile was attempted.
        train_tokens:              Total tokens in training shard.
        val_tokens:                Total tokens in validation shard.
        trainable_parameters:      Exact trainable parameter count.
    """

    device: str
    batch_size: int
    gradient_accumulation_steps: int
    effective_batch_size: int
    block_size: int
    vocab_size: int
    learning_rate: float
    min_learning_rate: float
    weight_decay: float
    beta1: float
    beta2: float
    grad_clip: float
    max_iters: int
    eval_interval: int
    eval_iters: int
    use_amp: bool
    amp_dtype: str
    compile_model: bool
    train_tokens: int
    val_tokens: int
    trainable_parameters: int


# ---------------------------------------------------------------------------
# Torch availability guard
# ---------------------------------------------------------------------------


def ensure_torch_available() -> None:
    """Raise a clean error if PyTorch is not installed.

    Raises:
        ValidationError: If ``torch`` could not be imported.
    """
    if torch is None:
        raise ValidationError(
            "PyTorch is required for training but is not installed.\n"
            "Install dependencies with:  pip install -r requirements.txt"
        )


# ---------------------------------------------------------------------------
# Config validation
# ---------------------------------------------------------------------------


def validate_training_config(train_config: dict) -> None:
    """Validate all required fields from ``config/train_config.json``.

    Args:
        train_config: Dictionary loaded from ``train_config.json``.

    Raises:
        ValidationError: If any required field is missing or invalid.
    """
    required_int_positive = [
        "batch_size",
        "gradient_accumulation_steps",
        "max_iters",
        "eval_interval",
        "eval_iters",
    ]
    for key in required_int_positive:
        val = train_config.get(key)
        if val is None:
            raise ValidationError(
                f"train_config.json: required field '{key}' is missing."
            )
        if not isinstance(val, int) or val <= 0:
            raise ValidationError(
                f"train_config.json: '{key}' must be a positive integer, got {val!r}."
            )

    # Floats that must be > 0
    for key in ("learning_rate", "min_learning_rate"):
        val = train_config.get(key)
        if val is None:
            raise ValidationError(
                f"train_config.json: required field '{key}' is missing."
            )
        try:
            fval = float(val)
        except (TypeError, ValueError):
            raise ValidationError(
                f"train_config.json: '{key}' must be a float, got {val!r}."
            )
        if fval <= 0.0:
            raise ValidationError(
                f"train_config.json: '{key}' must be > 0, got {fval}."
            )

    # min_lr must be <= learning_rate
    lr     = float(train_config.get("learning_rate", 1.0))
    min_lr = float(train_config.get("min_learning_rate", 1.0))
    if min_lr > lr:
        raise ValidationError(
            f"train_config.json: min_learning_rate ({min_lr}) must be "
            f"<= learning_rate ({lr})."
        )

    # weight_decay >= 0
    wd = train_config.get("weight_decay", 0.0)
    if float(wd) < 0.0:
        raise ValidationError(
            f"train_config.json: weight_decay must be >= 0, got {wd}."
        )

    # grad_clip >= 0
    gc = train_config.get("grad_clip", 0.0)
    if float(gc) < 0.0:
        raise ValidationError(
            f"train_config.json: grad_clip must be >= 0 (0 = disabled), got {gc}."
        )

    # beta1 and beta2 in (0, 1)
    for key in ("beta1", "beta2"):
        val = train_config.get(key)
        if val is not None:
            fval = float(val)
            if not (0.0 < fval < 1.0):
                raise ValidationError(
                    f"train_config.json: '{key}' must be in (0, 1), got {fval}."
                )


# ---------------------------------------------------------------------------
# Device resolution
# ---------------------------------------------------------------------------


def resolve_training_device(device_preference: str) -> str:
    """Resolve the compute device based on preference and availability.

    Priority order: ``"cuda"`` → ``"mps"`` → ``"cpu"``.
    Unknown preferences fall back to ``"auto"``.

    Args:
        device_preference: From ``train_config["device_preference"]``.
            Accepted values: ``"auto"``, ``"cuda"``, ``"mps"``, ``"cpu"``.

    Returns:
        str: One of ``"cuda"``, ``"mps"``, or ``"cpu"``.
    """
    ensure_torch_available()

    pref = str(device_preference).strip().lower()

    if pref == "cpu":
        return "cpu"

    if pref == "cuda":
        if torch.cuda.is_available():
            return "cuda"
        print_warning(
            "CUDA was requested (device_preference='cuda') but is not available. "
            "Falling back to CPU."
        )
        return "cpu"

    if pref == "mps":
        mps_ok = (
            hasattr(torch.backends, "mps")
            and torch.backends.mps.is_available()
        )
        if mps_ok:
            return "mps"
        print_warning(
            "MPS was requested (device_preference='mps') but is not available. "
            "Falling back to CPU."
        )
        return "cpu"

    # "auto" or anything unrecognised
    if pref != "auto":
        print_warning(
            f"Unrecognised device_preference '{device_preference}'. "
            "Using 'auto' (best available device)."
        )

    return get_default_device_name()


# ---------------------------------------------------------------------------
# AMP settings
# ---------------------------------------------------------------------------


def resolve_amp_settings(train_config: dict, device: str) -> dict[str, Any]:
    """Determine whether Automatic Mixed Precision should be enabled.

    Rules:
      - AMP is only possible on ``"cuda"`` or ``"mps"``.
      - ``amp_dtype="auto"`` → ``"bfloat16"`` on A100/H100, else ``"float16"``.
      - AMP is disabled on CPU regardless of config.

    Args:
        train_config: Loaded training config dictionary.
        device:       Resolved device string.

    Returns:
        dict with keys:
          ``use_amp`` (bool), ``amp_dtype`` (str), ``enabled_reason`` (str).
    """
    ensure_torch_available()

    requested = bool(train_config.get("use_amp", True))
    dtype_pref = str(train_config.get("amp_dtype", "auto")).lower()

    # AMP is useless (and may error) on CPU
    if device == "cpu":
        return {
            "use_amp": False,
            "amp_dtype": "float32",
            "enabled_reason": "AMP disabled — CPU device does not support mixed precision.",
        }

    if not requested:
        return {
            "use_amp": False,
            "amp_dtype": "float32",
            "enabled_reason": "AMP disabled — use_amp=false in train_config.json.",
        }

    # Resolve dtype
    if dtype_pref == "bfloat16":
        resolved_dtype = "bfloat16"
    elif dtype_pref == "float16":
        resolved_dtype = "float16"
    else:
        # auto: prefer bfloat16 if the GPU supports it (Ampere+)
        bf16_ok = (
            device == "cuda"
            and torch.cuda.is_available()
            and torch.cuda.is_bf16_supported()
        )
        resolved_dtype = "bfloat16" if bf16_ok else "float16"

    return {
        "use_amp": True,
        "amp_dtype": resolved_dtype,
        "enabled_reason": (
            f"AMP enabled — device={device}, dtype={resolved_dtype}."
        ),
    }


# ---------------------------------------------------------------------------
# Model construction helpers
# ---------------------------------------------------------------------------


def create_model_for_training(config: LocalForgeConfig, device: str):
    """Build a ``LocalForgeSLM`` and move it to the target device.

    Args:
        config: Validated ``LocalForgeConfig``.
        device: Resolved device string (``"cuda"``, ``"mps"``, ``"cpu"``).

    Returns:
        LocalForgeSLM: Model on the target device, in training mode.

    Raises:
        ValidationError: If PyTorch is not installed.
    """
    ensure_torch_available()
    model = LocalForgeSLM(config)
    model = model.to(device)
    model.train()
    return model


def maybe_compile_model(model, train_config: dict):
    """Optionally compile the model with ``torch.compile``.

    Compilation is skipped silently when:
      - ``compile_model`` is ``False`` in config.
      - ``torch.compile`` is unavailable (PyTorch < 2.0).
      - Compilation raises any exception.

    Args:
        model:        Built ``LocalForgeSLM`` instance.
        train_config: Training config dictionary.

    Returns:
        model: Either compiled or original, depending on outcome.
        bool:  True if compilation succeeded.
    """
    if not bool(train_config.get("compile_model", False)):
        return model, False

    if not hasattr(torch, "compile"):
        print_warning(
            "compile_model=true in config but torch.compile is not available. "
            "Upgrade to PyTorch >= 2.0 to enable compilation. Skipping."
        )
        return model, False

    try:
        compiled = torch.compile(model)
        print_info("torch.compile succeeded — compiled model is active.")
        return compiled, True
    except Exception as exc:  # noqa: BLE001
        print_warning(
            f"torch.compile failed ({type(exc).__name__}: {exc}). "
            "Proceeding with the uncompiled model."
        )
        return model, False


# ---------------------------------------------------------------------------
# Optimizer
# ---------------------------------------------------------------------------


def create_optimizer(model, train_config: dict):
    """Create an AdamW optimizer for ``model``.

    Does NOT call ``optimizer.step()`` — that is Phase 4 Step 14.

    Args:
        model:        Built (and optionally compiled) ``LocalForgeSLM``.
        train_config: Training config dictionary.

    Returns:
        torch.optim.AdamW: Configured optimizer (not yet stepped).

    Raises:
        ValidationError: If PyTorch is not installed.
    """
    ensure_torch_available()

    lr           = float(train_config.get("learning_rate", 3e-4))
    weight_decay = float(train_config.get("weight_decay",  0.1))
    beta1        = float(train_config.get("beta1",         0.9))
    beta2        = float(train_config.get("beta2",         0.95))

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=lr,
        betas=(beta1, beta2),
        weight_decay=weight_decay,
    )
    return optimizer


# ---------------------------------------------------------------------------
# Effective batch size
# ---------------------------------------------------------------------------


def get_effective_batch_size(batch_size: int, gradient_accumulation_steps: int) -> int:
    """Return the effective batch size after gradient accumulation.

    Args:
        batch_size:                  Per-step micro-batch size.
        gradient_accumulation_steps: Number of accumulation steps.

    Returns:
        int: ``batch_size * gradient_accumulation_steps``.
    """
    return batch_size * gradient_accumulation_steps


# ---------------------------------------------------------------------------
# Dataset readiness verification
# ---------------------------------------------------------------------------


def verify_dataset_ready_for_training(model_config: LocalForgeConfig) -> dict[str, Any]:
    """Check that shards exist and are consistent with the model config.

    Calls :func:`~src.dataset.get_dataset_summary`, then verifies that:
      - ``meta["vocab_size"]`` matches ``model_config.vocab_size``.
      - ``meta["block_size"]`` >= ``model_config.block_size``
        (shards must be at least as long as the model's context window).

    Args:
        model_config: Validated ``LocalForgeConfig``.

    Returns:
        dict: Dataset summary from :func:`~src.dataset.get_dataset_summary`.

    Raises:
        DataPipelineError: If shards are missing, corrupt, or inconsistent
                           with the model configuration.
    """
    summary = get_dataset_summary()

    shard_vocab = int(summary["vocab_size"])
    shard_block = int(summary["block_size"])

    if shard_vocab != model_config.vocab_size:
        raise DataPipelineError(
            f"Vocabulary size mismatch:\n"
            f"  Shard meta:   vocab_size = {shard_vocab}\n"
            f"  model_config: vocab_size = {model_config.vocab_size}\n"
            "Retrain the tokenizer and regenerate shards, or update "
            "model_config.json to match the shard vocabulary."
        )

    if shard_block < model_config.block_size:
        raise DataPipelineError(
            f"Block size mismatch:\n"
            f"  Shard meta:   block_size = {shard_block}\n"
            f"  model_config: block_size = {model_config.block_size}\n"
            "Regenerate shards with a larger block_size, or reduce "
            "model_config.block_size to match the shards."
        )

    return summary


# ---------------------------------------------------------------------------
# Batch loading helper
# ---------------------------------------------------------------------------


def load_setup_batch(batch_size: int, block_size: int, device: str):
    """Load one training batch for the forward-only setup check.

    Args:
        batch_size: Number of sequences.
        block_size: Sequence length.
        device:     Target device string.

    Returns:
        tuple: ``(x, y)`` — both ``torch.long`` tensors of shape
               ``[batch_size, block_size]``.

    Raises:
        DataPipelineError: On any shard or loading problem.
    """
    return get_batch("train", batch_size=batch_size, block_size=block_size, device=device)


# ---------------------------------------------------------------------------
# Forward-only training setup check
# ---------------------------------------------------------------------------


def run_forward_only_training_setup_check(model, x, y) -> dict[str, Any]:
    """Run one forward pass (no backward) to confirm end-to-end readiness.

    The model is set to ``eval()`` mode and wrapped in ``torch.no_grad()``
    so that no gradients are computed and no parameters are modified.

    Args:
        model: Built (and optionally compiled) ``LocalForgeSLM``.
        x:     Input token tensor  ``[B, T]``.
        y:     Target token tensor ``[B, T]``.

    Returns:
        dict: Summary with keys:
          ``logits_shape``, ``loss_value``, ``loss_finite``, ``passed``.

    Raises:
        ValidationError:  If PyTorch is not available.
        ModelShapeError:  If logits shape is unexpected.
    """
    ensure_torch_available()

    model.eval()

    with torch.no_grad():
        logits, loss = model(x, y)

    # Validate logits shape: [B, T, vocab_size]
    B, T = x.shape
    expected_vocab = model.config.vocab_size
    if logits.ndim != 3:
        from src.errors import ModelShapeError
        raise ModelShapeError(
            f"Forward check: expected logits to be 3D [B, T, vocab_size], "
            f"got shape {tuple(logits.shape)}."
        )
    if logits.shape[0] != B or logits.shape[1] != T or logits.shape[2] != expected_vocab:
        from src.errors import ModelShapeError
        raise ModelShapeError(
            f"Forward check: expected logits shape ({B}, {T}, {expected_vocab}), "
            f"got {tuple(logits.shape)}."
        )

    loss_value = float(loss.item())
    loss_finite = bool(torch.isfinite(loss).item())

    # Restore training mode after the check
    model.train()

    return {
        "logits_shape": tuple(logits.shape),
        "loss_value":   loss_value,
        "loss_finite":  loss_finite,
        "passed":       loss_finite,
    }


# ---------------------------------------------------------------------------
# Orchestration — build_training_setup
# ---------------------------------------------------------------------------


def build_training_setup():
    """Orchestrate the full training setup sequence.

    Steps performed (in order):
      1. Ensure PyTorch is installed.
      2. Load and validate train_config.json.
      3. Load model config and build LocalForgeConfig.
      4. Set global random seed.
      5. Resolve training device.
      6. Resolve AMP settings.
      7. Verify dataset shards are ready and consistent.
      8. Create model and move to device.
      9. Optionally compile the model.
      10. Create AdamW optimizer.
      11. Calculate effective batch size.
      12. Count trainable parameters.

    Returns:
        tuple: ``(model, optimizer, TrainingSetup, extra_dict)``

    Raises:
        ValidationError:    On config or PyTorch availability issues.
        DataPipelineError:  On shard issues.
        ModelShapeError:    On model construction issues.
    """
    # 1. PyTorch
    ensure_torch_available()

    # 2. Training config
    safe_print_step("training", "Loading and validating training config…")
    train_config = load_train_config()
    validate_training_config(train_config)

    # 3. Model config
    safe_print_step("model", "Loading model config…")
    model_config = load_local_forge_config()

    # 4. Seed
    seed = int(train_config.get("random_seed", 1337))
    set_global_seed(seed)

    # 5. Device
    safe_print_step("model", "Resolving training device…")
    device_pref = str(train_config.get("device_preference", "auto"))
    device = resolve_training_device(device_pref)
    print_info(f"Training device resolved: {device}")

    # 6. AMP
    amp_settings = resolve_amp_settings(train_config, device)
    print_info(amp_settings["enabled_reason"])

    # 7. Dataset
    safe_print_step("data", "Verifying dataset shards…")
    dataset_summary = verify_dataset_ready_for_training(model_config)

    # 8. Model
    safe_print_step("model", "Building model and moving to device…")
    model = create_model_for_training(model_config, device)

    # 9. Compile
    compile_requested = bool(train_config.get("compile_model", False))
    model, compiled = maybe_compile_model(model, train_config)

    # 10. Optimizer
    safe_print_step("training", "Creating AdamW optimizer…")
    optimizer = create_optimizer(model, train_config)

    # 11. Effective batch size
    batch_size = int(train_config.get("batch_size", 8))
    grad_accum = int(train_config.get("gradient_accumulation_steps", 4))
    effective_bs = get_effective_batch_size(batch_size, grad_accum)

    # 12. Trainable parameters
    trainable_params = count_trainable_parameters(model)

    # Assemble TrainingSetup
    setup = TrainingSetup(
        device                      = device,
        batch_size                  = batch_size,
        gradient_accumulation_steps = grad_accum,
        effective_batch_size        = effective_bs,
        block_size                  = model_config.block_size,
        vocab_size                  = model_config.vocab_size,
        learning_rate               = float(train_config.get("learning_rate", 3e-4)),
        min_learning_rate           = float(train_config.get("min_learning_rate", 3e-5)),
        weight_decay                = float(train_config.get("weight_decay", 0.1)),
        beta1                       = float(train_config.get("beta1", 0.9)),
        beta2                       = float(train_config.get("beta2", 0.95)),
        grad_clip                   = float(train_config.get("grad_clip", 1.0)),
        max_iters                   = int(train_config.get("max_iters", 5000)),
        eval_interval               = int(train_config.get("eval_interval", 250)),
        eval_iters                  = int(train_config.get("eval_iters", 50)),
        use_amp                     = bool(amp_settings["use_amp"]),
        amp_dtype                   = str(amp_settings["amp_dtype"]),
        compile_model               = compiled,
        train_tokens                = int(dataset_summary["train_tokens"]),
        val_tokens                  = int(dataset_summary["val_tokens"]),
        trainable_parameters        = trainable_params,
    )

    extra = {
        "dataset_summary": dataset_summary,
        "amp_settings":    amp_settings,
        "compile_requested": compile_requested,
        "seed":            seed,
    }

    return model, optimizer, setup, extra


# ---------------------------------------------------------------------------
# Dashboard printer
# ---------------------------------------------------------------------------


def print_training_setup_dashboard(setup: TrainingSetup, extra: dict) -> None:
    """Print a Rich dashboard summarising the complete training setup.

    Four tables are printed:
      1. Training Hyperparameters
      2. Dataset Readiness
      3. Model Readiness
      4. Runtime Features

    Args:
        setup: Populated :class:`TrainingSetup` dataclass.
        extra: Extra dict returned alongside ``setup`` by
               :func:`build_training_setup`.
    """
    # 1. Training Hyperparameters
    print_config_table(
        "Training Hyperparameters",
        {
            "device":                     setup.device,
            "batch_size":                 setup.batch_size,
            "gradient_accumulation_steps": setup.gradient_accumulation_steps,
            "effective_batch_size":        setup.effective_batch_size,
            "block_size":                 setup.block_size,
            "learning_rate":              setup.learning_rate,
            "min_learning_rate":          setup.min_learning_rate,
            "weight_decay":               setup.weight_decay,
            "beta1":                      setup.beta1,
            "beta2":                      setup.beta2,
            "grad_clip":                  setup.grad_clip,
            "max_iters":                  setup.max_iters,
            "eval_interval":              setup.eval_interval,
            "eval_iters":                 setup.eval_iters,
            "random_seed":                extra.get("seed", "N/A"),
        },
    )

    # 2. Dataset Readiness
    ds = extra.get("dataset_summary", {})
    print_config_table(
        "Dataset Readiness",
        {
            "vocab_size":   setup.vocab_size,
            "block_size":   ds.get("block_size", setup.block_size),
            "dtype":        ds.get("dtype", "N/A"),
            "train_tokens": f"{setup.train_tokens:,}",
            "val_tokens":   f"{setup.val_tokens:,}",
            "total_tokens": f"{setup.train_tokens + setup.val_tokens:,}",
            "train_bin":    ds.get("train_bin_path", "N/A"),
            "val_bin":      ds.get("val_bin_path",   "N/A"),
        },
    )

    # 3. Model Readiness
    print_config_table(
        "Model Readiness",
        {
            "trainable_parameters": format_parameter_count(setup.trainable_parameters),
            "vocab_size":           setup.vocab_size,
            "block_size":           setup.block_size,
            "model_compiled":       setup.compile_model,
        },
    )

    # 4. Runtime Features
    print_config_table(
        "Runtime Features",
        {
            "mixed_precision (AMP)": setup.use_amp,
            "amp_dtype":             setup.amp_dtype,
            "compile_model":         setup.compile_model,
            "compile_requested":     extra.get("compile_requested", False),
        },
    )


# ---------------------------------------------------------------------------
# Public entry-point — run_training_setup_check
# ---------------------------------------------------------------------------


def run_training_setup_check() -> dict[str, Any]:
    """Run the full training setup check and return a summary dict.

    Steps:
      1. ``build_training_setup()``   — all orchestration.
      2. Print the setup dashboard.
      3. Load a small batch (batch_size capped at 2, block_size capped at 8).
      4. Run a single forward-only pass to confirm end-to-end readiness.
      5. Print success panel and a "no training yet" warning.

    Returns:
        dict: Combined summary of setup, dataset, and forward check results.

    Raises:
        ValidationError:   If config or PyTorch issues prevent setup.
        DataPipelineError: If shards are missing or inconsistent.
        ModelShapeError:   If the forward pass produces an unexpected shape.
    """
    safe_print_step("training", "Phase 4 — Training Setup Check")

    # Build everything
    model, optimizer, setup, extra = build_training_setup()

    # Print dashboard
    print_training_setup_dashboard(setup, extra)

    # Forward check with a tiny batch (safe on CPU, fast everywhere)
    check_bs = min(setup.batch_size, 2)
    check_bl = min(setup.block_size, 8)

    safe_print_step("training", f"Forward-only check  (batch={check_bs}, block={check_bl})…")
    x, y = load_setup_batch(check_bs, check_bl, setup.device)
    forward_result = run_forward_only_training_setup_check(model, x, y)

    if forward_result["passed"]:
        print_success(
            f"Forward pass OK — "
            f"logits {forward_result['logits_shape']}, "
            f"loss = {forward_result['loss_value']:.4f} (finite)"
        )
    else:
        from src.errors import ModelShapeError
        raise ModelShapeError(
            f"Forward-only check produced a non-finite loss "
            f"({forward_result['loss_value']}). "
            "Check model config, data shards, and device selection."
        )

    print_success(
        "Training setup readiness check passed. "
        "All components are correctly initialised and ready."
    )
    print_warning(
        "The real training loop (gradient updates, LR scheduling, "
        "checkpointing) is not yet implemented. "
        "It will be added in Phase 4, Step 14."
    )

    return {
        "setup":          asdict(setup),
        "forward_result": forward_result,
        "device":         setup.device,
        "trainable_parameters": setup.trainable_parameters,
    }


# ---------------------------------------------------------------------------
# ── STEP 14: TRAINING LOOP COMPONENTS ────────────────────────────────────
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# TrainingLoopState dataclass
# ---------------------------------------------------------------------------


@dataclass
class TrainingLoopState:
    """Snapshot of in-progress training metrics for logging and display.

    Contains only plain Python values — no tensors, no model references.

    Attributes:
        iteration:       Current optimiser step (0-indexed).
        max_iters:       Total planned optimiser steps.
        tokens_seen:     Cumulative token count processed so far.
        running_loss:    Exponential-smoothed loss for display.
        current_loss:    Raw loss from the most recent iteration.
        learning_rate:   Learning rate used at this iteration.
        elapsed_seconds: Wall-clock seconds since training started.
        device:          Device string (``"cpu"``, ``"cuda"``, ``"mps"``).
    """

    iteration: int
    max_iters: int
    tokens_seen: int
    running_loss: float
    current_loss: float
    learning_rate: float
    elapsed_seconds: float
    device: str


# ---------------------------------------------------------------------------
# Path helpers
# ---------------------------------------------------------------------------


def make_relative_path(path: Path) -> str:
    """Return a POSIX-style relative path string anchored at PROJECT_ROOT.

    Falls back to ``str(path)`` when the path is outside the project root.

    Args:
        path: Absolute or relative ``Path`` object.

    Returns:
        str: Relative POSIX path string.
    """
    try:
        return path.relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return str(path)


def resolve_project_path(relative_path: str | Path) -> Path:
    """Resolve a relative path under the project root.

    Args:
        relative_path: A relative path string or ``Path``.

    Returns:
        Path: Resolved absolute path under ``PROJECT_ROOT``.

    Raises:
        ValidationError: If the path is absolute (machine-specific paths
                         are not allowed for portability).
    """
    p = Path(relative_path)
    if p.is_absolute():
        raise ValidationError(
            f"Absolute paths are not allowed in config. Found: {p}\n"
            "Use a relative path such as 'logs/train_log.jsonl'."
        )
    return (PROJECT_ROOT / p).resolve()


# ---------------------------------------------------------------------------
# Learning rate scheduler
# ---------------------------------------------------------------------------


def get_learning_rate(iteration: int, train_config: dict[str, Any]) -> float:
    """Compute the learning rate for a given iteration.

    Schedule:
      1. **Linear warmup** (0 → ``warmup_iters``):
         ``lr * (iter + 1) / max(1, warmup_iters)``
      2. **Cosine decay** (``warmup_iters`` → ``lr_decay_iters``):
         Decays from ``learning_rate`` down to ``min_learning_rate``.
      3. **Floor** (> ``lr_decay_iters``):
         Always returns ``min_learning_rate``.

    Args:
        iteration:    Current optimiser step (0-indexed).
        train_config: Training config dictionary.

    Returns:
        float: Learning rate to use at this iteration.
    """
    lr       = float(train_config.get("learning_rate",     3e-4))
    min_lr   = float(train_config.get("min_learning_rate", 3e-5))
    warmup   = int(train_config.get("warmup_iters",        200))
    decay_to = int(train_config.get("lr_decay_iters",      5000))

    # Phase 1 — linear warmup
    if iteration < warmup:
        return lr * (iteration + 1) / max(1, warmup)

    # Phase 3 — past decay horizon, hold at minimum
    if iteration > decay_to:
        return min_lr

    # Phase 2 — cosine decay
    decay_ratio = (iteration - warmup) / max(1, decay_to - warmup)
    decay_ratio = max(0.0, min(1.0, decay_ratio))          # clamp to [0, 1]
    coeff = 0.5 * (1.0 + math.cos(math.pi * decay_ratio))
    return min_lr + coeff * (lr - min_lr)


# ---------------------------------------------------------------------------
# Optimizer LR setter
# ---------------------------------------------------------------------------


def set_optimizer_learning_rate(optimizer, learning_rate: float) -> None:
    """Update every parameter group in the optimizer to ``learning_rate``.

    Does NOT call ``optimizer.step()``.

    Args:
        optimizer:     ``torch.optim.AdamW`` instance.
        learning_rate: New learning rate to apply.
    """
    for param_group in optimizer.param_groups:
        param_group["lr"] = learning_rate


# ---------------------------------------------------------------------------
# AMP context manager
# ---------------------------------------------------------------------------


def get_amp_context(device: str, amp_summary: dict[str, Any]):
    """Return the appropriate context manager for a forward pass.

    - AMP disabled → ``nullcontext()`` (gradients remain enabled).
    - AMP on CUDA  → ``torch.autocast("cuda", dtype=...)``.
    - AMP on non-CUDA (e.g. MPS) → ``nullcontext()`` with a warning.

    Do NOT use ``torch.no_grad()`` during training — gradients must flow.

    Args:
        device:      Resolved device string.
        amp_summary: Dict returned by :func:`resolve_amp_settings`.

    Returns:
        Context manager wrapping the forward pass.

    Raises:
        ValidationError: If PyTorch is not installed.
    """
    ensure_torch_available()

    use_amp   = bool(amp_summary.get("use_amp", False))
    amp_dtype = str(amp_summary.get("amp_dtype", "float32"))

    if not use_amp:
        return nullcontext()

    if device == "cuda":
        dtype_map = {
            "float16":  torch.float16,
            "bfloat16": torch.bfloat16,
        }
        pt_dtype = dtype_map.get(amp_dtype, torch.float16)
        return torch.autocast(device_type="cuda", dtype=pt_dtype)

    # AMP requested but device is not CUDA (e.g. MPS or CPU)
    print_warning(
        f"AMP was requested but device is '{device}' — "
        "torch.autocast is only used for CUDA. Falling back to full precision."
    )
    return nullcontext()


# ---------------------------------------------------------------------------
# GradScaler factory
# ---------------------------------------------------------------------------


def create_grad_scaler(device: str, amp_summary: dict[str, Any]):
    """Create a ``GradScaler`` for float16 AMP on CUDA, or return ``None``.

    A scaler is only needed when:
      - Device is ``"cuda"``
      - AMP is enabled
      - AMP dtype is ``"float16"``

    bfloat16 does not overflow the way float16 does, so no scaler is needed.

    Args:
        device:      Resolved device string.
        amp_summary: Dict returned by :func:`resolve_amp_settings`.

    Returns:
        ``torch.amp.GradScaler`` or ``None``.

    Raises:
        ValidationError: If PyTorch is not installed.
    """
    ensure_torch_available()

    use_amp   = bool(amp_summary.get("use_amp", False))
    amp_dtype = str(amp_summary.get("amp_dtype", "float32"))

    if not use_amp or device != "cuda" or amp_dtype != "float16":
        return None

    # Prefer the newer API (PyTorch >= 2.0); fall back to legacy
    if hasattr(torch.amp, "GradScaler"):
        return torch.amp.GradScaler("cuda")
    return torch.cuda.amp.GradScaler()  # type: ignore[attr-defined]


# ---------------------------------------------------------------------------
# Loss validation
# ---------------------------------------------------------------------------


def validate_training_loss(loss, iteration: int) -> None:
    """Raise a clean error if training loss is non-finite.

    Args:
        loss:      Scalar loss tensor from the model forward pass.
        iteration: Current iteration number (for the error message).

    Raises:
        ValidationError: If ``loss`` is ``None``, non-scalar, ``NaN``, or ``Inf``.
    """
    if loss is None:
        raise ValidationError(
            f"Training loss is None at iteration {iteration}. "
            "Check the model forward pass and dataset."
        )
    if loss.ndim != 0:
        raise ValidationError(
            f"Training loss at iteration {iteration} is not a scalar — "
            f"shape {tuple(loss.shape)}. "
            "The model must return a scalar cross-entropy loss."
        )
    if not torch.isfinite(loss).item():
        raise ValidationError(
            f"Training loss became NaN or Inf at iteration {iteration}. "
            "Stop training and check data/model config.\n"
            "Tips: reduce learning_rate, keep grad_clip enabled, "
            "run  python main.py --check-full-model  to verify the model."
        )


# ---------------------------------------------------------------------------
# JSONL logging
# ---------------------------------------------------------------------------


def append_jsonl_log(log_path: Path, record: dict[str, Any]) -> None:
    """Append one JSON record to a JSONL log file.

    Creates parent directories automatically.  Each call writes exactly
    one line containing a JSON object.

    Args:
        log_path: Absolute path to the ``.jsonl`` file.
        record:   Dictionary to serialise.  Must not contain tensors.
    """
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def build_train_log_record(
    *,
    iteration: int,
    train_loss: float,
    learning_rate: float,
    tokens_seen: int,
    elapsed_seconds: float,
    device: str,
    batch_size: int,
    block_size: int,
    gradient_accumulation_steps: int,
) -> dict[str, Any]:
    """Build a lightweight JSONL record for one training log entry.

    Args:
        iteration:                   Current optimiser step.
        train_loss:                  Average unscaled loss at this iteration.
        learning_rate:               Learning rate used at this iteration.
        tokens_seen:                 Cumulative tokens processed.
        elapsed_seconds:             Wall-clock seconds since training started.
        device:                      Device string.
        batch_size:                  Per-step micro-batch size.
        block_size:                  Sequence length.
        gradient_accumulation_steps: Accumulation steps per optimiser update.

    Returns:
        dict: Log record ready for :func:`append_jsonl_log`.
    """
    return {
        "type":                        "train",
        "created_at":                  datetime.now(tz=timezone.utc).isoformat(),
        "iteration":                   iteration,
        "train_loss":                  round(train_loss, 6),
        "learning_rate":               learning_rate,
        "tokens_seen":                 tokens_seen,
        "elapsed_seconds":             round(elapsed_seconds, 3),
        "device":                      device,
        "batch_size":                  batch_size,
        "block_size":                  block_size,
        "gradient_accumulation_steps": gradient_accumulation_steps,
    }


# ---------------------------------------------------------------------------
# Single training iteration
# ---------------------------------------------------------------------------


def train_single_iteration(
    *,
    model,
    optimizer,
    train_config: dict[str, Any],
    setup: TrainingSetup,
    amp_summary: dict[str, Any],
    scaler,
    iteration: int,
) -> float:
    """Perform one optimiser update using gradient accumulation.

    Steps:
      1. Set model to ``train()`` mode.
      2. Calculate and apply the learning rate for this iteration.
      3. Zero gradients (``set_to_none=True`` for efficiency).
      4. For each micro-step in ``gradient_accumulation_steps``:
         a. Load a fresh training batch.
         b. Forward pass under AMP context.
         c. Validate loss is finite.
         d. Scale loss by ``1 / gradient_accumulation_steps``.
         e. Backward pass (scaler-aware if applicable).
         f. Accumulate unscaled loss for logging.
      5. Unscale gradients (if using float16 scaler).
      6. Clip gradient norm to ``setup.grad_clip``.
      7. Optimizer step (scaler-aware if applicable).
      8. Return average unscaled loss across all micro-steps.

    Args:
        model:        Built ``LocalForgeSLM`` in training mode.
        optimizer:    ``torch.optim.AdamW`` instance.
        train_config: Training config dictionary.
        setup:        Populated :class:`TrainingSetup`.
        amp_summary:  AMP settings dict from :func:`resolve_amp_settings`.
        scaler:       ``GradScaler`` or ``None``.
        iteration:    Current optimiser step (0-indexed).

    Returns:
        float: Average unscaled cross-entropy loss over accumulation steps.

    Raises:
        ValidationError: If loss becomes NaN or Inf.
    """
    ensure_torch_available()

    # 1. Training mode
    model.train()

    # 2. Learning rate
    lr = get_learning_rate(iteration, train_config)
    set_optimizer_learning_rate(optimizer, lr)

    # 3. Zero gradients
    optimizer.zero_grad(set_to_none=True)

    # 4. Gradient accumulation
    total_loss = 0.0
    amp_ctx = get_amp_context(setup.device, amp_summary)

    for _micro_step in range(setup.gradient_accumulation_steps):
        x, y = get_batch(
            "train",
            batch_size=setup.batch_size,
            block_size=setup.block_size,
            device=setup.device,
        )

        with amp_ctx:
            _logits, loss = model(x, y)

        validate_training_loss(loss, iteration)

        # Scale loss for accumulation so effective gradient == mean over steps
        loss_for_backward = loss / setup.gradient_accumulation_steps

        if scaler is not None:
            scaler.scale(loss_for_backward).backward()
        else:
            loss_for_backward.backward()

        total_loss += float(loss.detach().item())

    # 5. Unscale before clipping (only needed with GradScaler)
    if scaler is not None:
        scaler.unscale_(optimizer)

    # 6. Gradient clipping
    if setup.grad_clip > 0.0:
        torch.nn.utils.clip_grad_norm_(model.parameters(), setup.grad_clip)

    # 7. Optimizer step
    if scaler is not None:
        scaler.step(optimizer)
        scaler.update()
    else:
        optimizer.step()

    # 8. Return average unscaled loss
    return total_loss / setup.gradient_accumulation_steps


# ---------------------------------------------------------------------------
# Full training loop
# ---------------------------------------------------------------------------


def run_training_loop(
    max_iters_override: int | None = None,
    *,
    force_resume: bool = False,
) -> dict[str, Any]:
    """Run the real local training loop with validation and checkpointing.

    What this does (Steps 13–16):
      - Full training setup.
      - Optional resume from checkpoint.
      - Cosine LR schedule with linear warmup.
      - Gradient accumulation.
      - AMP-safe forward pass.
      - Backward + gradient clip + optimizer step.
      - Periodic validation every ``eval_interval`` steps.
      - Latest checkpoint saved after each validation and at final iter.
      - Best checkpoint saved when validation loss improves.
      - JSONL train, validation, and checkpoint log records.
      - Safe ``KeyboardInterrupt`` handling with checkpoint attempt.

    Args:
        max_iters_override: Overrides ``train_config["max_iters"]``.
                            This is the *target maximum iteration*, not an
                            additional count on top of a resumed checkpoint.
        force_resume:       If ``True``, treat as if
                            ``resume_from_checkpoint=True`` in config.

    Returns:
        dict: Full summary including checkpoint paths and resume status.
    """
    safe_print_step("training", "🚀 Phase 4, Step 16 — Training Loop with Checkpoints")

    # ------------------------------------------------------------------
    # 1. Build training setup
    # ------------------------------------------------------------------
    model, optimizer, setup, extra = build_training_setup()
    print_training_setup_dashboard(setup, extra)

    # ------------------------------------------------------------------
    # 2. Configs
    # ------------------------------------------------------------------
    train_config = load_train_config()
    model_config = load_model_config()

    # Allow force_resume to override config temporarily
    if force_resume:
        train_config = dict(train_config)  # shallow copy — do not mutate file
        train_config["resume_from_checkpoint"] = True

    validate_eval_config(train_config)

    # ------------------------------------------------------------------
    # 3. max_iters
    # ------------------------------------------------------------------
    max_iters = setup.max_iters
    if max_iters_override is not None:
        if not isinstance(max_iters_override, int) or max_iters_override <= 0:
            raise ValidationError(
                f"max_iters_override must be a positive integer, "
                f"got {max_iters_override!r}."
            )
        max_iters = max_iters_override
        print_warning(
            f"max_iters overridden to {max_iters} "
            f"(config default: {setup.max_iters})."
        )

    log_interval  = int(train_config.get("log_interval",  10))
    eval_interval = int(train_config.get("eval_interval", 250))

    # ------------------------------------------------------------------
    # 4. GradScaler
    # ------------------------------------------------------------------
    amp_summary = extra["amp_summary"]
    scaler = create_grad_scaler(setup.device, amp_summary)

    # ------------------------------------------------------------------
    # 5. Resume
    # ------------------------------------------------------------------
    resume_result = maybe_resume_training(
        model        = model,
        optimizer    = optimizer,
        train_config = train_config,
        device       = setup.device,
        scaler       = scaler,
    )

    if resume_result is None:
        start_iteration    = 0
        tokens_seen        = 0
        best_val_loss_seen: float | None = None
        resumed_from_ckpt  = False
    else:
        start_iteration    = resume_result.next_iteration
        tokens_seen        = resume_result.tokens_seen
        best_val_loss_seen = resume_result.best_val_loss
        resumed_from_ckpt  = True
        print_success("Training resumed from checkpoint.")

    # Nothing to train if already past max_iters
    if start_iteration >= max_iters:
        print_warning(
            f"Checkpoint iteration ({start_iteration}) is already at or "
            f"beyond max_iters ({max_iters}). Nothing to train.\n"
            f"Use a larger --train-iters value, e.g. "
            f"--train-iters {start_iteration + 10}."
        )
        return {
            "iterations_completed": 0,
            "start_iteration":      start_iteration,
            "final_iteration":      start_iteration,
            "final_train_loss":     None,
            "final_val_loss":       None,
            "best_val_loss_seen":   best_val_loss_seen,
            "validation_runs":      0,
            "tokens_seen":          tokens_seen,
            "elapsed_seconds":      0.0,
            "device":               setup.device,
            "log_path":             "N/A",
            "latest_checkpoint_path": train_config.get("latest_checkpoint_path", "checkpoints/latest.pt"),
            "best_checkpoint_path":   train_config.get("best_checkpoint_path", "checkpoints/best.pt"),
            "resumed_from_checkpoint": resumed_from_ckpt,
            "interrupted":          False,
        }

    # ------------------------------------------------------------------
    # 6. Log path
    # ------------------------------------------------------------------
    raw_log_path = train_config.get("train_log_path", "logs/train_log.jsonl")
    log_path = resolve_project_path(raw_log_path)

    if log_path.exists():
        print_warning(
            f"Existing train log found at {make_relative_path(log_path)}. "
            "New entries will be appended."
        )

    # ------------------------------------------------------------------
    # 7. Pre-loop info
    # ------------------------------------------------------------------
    print_info(
        f"Training from iter {start_iteration} to {max_iters}  "
        f"| validation every {eval_interval}  "
        f"| effective batch = {setup.effective_batch_size}  "
        f"| device = {setup.device}"
    )

    # ------------------------------------------------------------------
    # 8. Training state
    # ------------------------------------------------------------------
    start_time         = time.monotonic()
    running_loss       = 0.0
    last_train_loss    = float("nan")
    last_val_loss: float | None      = None
    validation_runs    = 0
    interrupted        = False
    latest_ckpt_saved  = False

    tokens_per_iter = (
        setup.batch_size * setup.block_size * setup.gradient_accumulation_steps
    )

    latest_ckpt_path = train_config.get("latest_checkpoint_path", "checkpoints/latest.pt")
    best_ckpt_path   = train_config.get("best_checkpoint_path",   "checkpoints/best.pt")

    # ------------------------------------------------------------------
    # 9. Training loop
    # ------------------------------------------------------------------
    try:
        for iteration in range(start_iteration, max_iters):
            iter_loss = train_single_iteration(
                model        = model,
                optimizer    = optimizer,
                train_config = train_config,
                setup        = setup,
                amp_summary  = amp_summary,
                scaler       = scaler,
                iteration    = iteration,
            )

            tokens_seen    += tokens_per_iter
            last_train_loss = iter_loss

            if iteration == start_iteration:
                running_loss = iter_loss
            else:
                running_loss = 0.9 * running_loss + 0.1 * iter_loss

            elapsed = time.monotonic() - start_time

            # ----------------------------------------------------------
            # Train log every log_interval
            # ----------------------------------------------------------
            if (iteration + 1) % log_interval == 0 or iteration == max_iters - 1:
                current_lr = get_learning_rate(iteration, train_config)
                record = build_train_log_record(
                    iteration                   = iteration + 1,
                    train_loss                  = iter_loss,
                    learning_rate               = current_lr,
                    tokens_seen                 = tokens_seen,
                    elapsed_seconds             = elapsed,
                    device                      = setup.device,
                    batch_size                  = setup.batch_size,
                    block_size                  = setup.block_size,
                    gradient_accumulation_steps = setup.gradient_accumulation_steps,
                )
                append_jsonl_log(log_path, record)

                val_str = f"| val {last_val_loss:.4f} " if last_val_loss is not None else ""
                print_info(
                    f"iter {iteration + 1:>{len(str(max_iters))}}/{max_iters}  "
                    f"| loss {iter_loss:.4f}  "
                    f"{val_str}"
                    f"| lr {current_lr:.2e}  "
                    f"| tokens {tokens_seen:,}  "
                    f"| {elapsed:.1f}s"
                )

            # ----------------------------------------------------------
            # Validation + checkpointing
            # ----------------------------------------------------------
            is_eval_step  = (iteration + 1) % eval_interval == 0
            is_final_iter = iteration == max_iters - 1
            run_val = is_eval_step or (
                is_final_iter and (iteration + 1) % eval_interval != 0
            )

            if run_val:
                elapsed_now = time.monotonic() - start_time
                val_result = run_validation_evaluation(
                    model           = model,
                    setup           = setup,
                    train_config    = train_config,
                    amp_summary     = amp_summary,
                    iteration       = iteration + 1,
                    elapsed_seconds = elapsed_now,
                )

                # Validation JSONL
                val_record = build_validation_log_record(
                    iteration            = val_result.iteration,
                    train_loss_estimate  = val_result.train_loss_estimate,
                    val_loss             = val_result.val_loss,
                    elapsed_seconds      = val_result.elapsed_seconds,
                    device               = setup.device,
                    eval_iters           = val_result.eval_iters,
                    overfitting_warning  = val_result.overfitting_warning,
                    overfitting_message  = val_result.overfitting_message,
                )
                append_jsonl_log(log_path, val_record)

                last_val_loss = val_result.val_loss
                validation_runs += 1

                # Best checkpoint
                is_best = (
                    best_val_loss_seen is None
                    or val_result.val_loss < best_val_loss_seen
                )
                if is_best:
                    best_val_loss_seen = val_result.val_loss
                    best_result = save_training_checkpoint(
                        checkpoint_type = "best",
                        model           = model,
                        optimizer       = optimizer,
                        train_config    = train_config,
                        model_config    = model_config,
                        iteration       = iteration + 1,
                        train_loss      = last_train_loss,
                        val_loss        = last_val_loss,
                        best_val_loss   = best_val_loss_seen,
                        tokens_seen     = tokens_seen,
                        scaler          = scaler,
                        extra           = {
                            "phase": "Phase 4 Step 16",
                            "note":  "Best checkpoint based on validation loss.",
                        },
                    )
                    append_jsonl_log(log_path, build_checkpoint_log_record(best_result))

                # Latest checkpoint
                latest_result = save_training_checkpoint(
                    checkpoint_type = "latest",
                    model           = model,
                    optimizer       = optimizer,
                    train_config    = train_config,
                    model_config    = model_config,
                    iteration       = iteration + 1,
                    train_loss      = last_train_loss,
                    val_loss        = last_val_loss,
                    best_val_loss   = best_val_loss_seen,
                    tokens_seen     = tokens_seen,
                    scaler          = scaler,
                    extra           = {
                        "phase": "Phase 4 Step 16",
                        "note":  "Latest checkpoint for resume training.",
                    },
                )
                append_jsonl_log(log_path, build_checkpoint_log_record(latest_result))
                latest_ckpt_saved = True

    except KeyboardInterrupt:
        interrupted = True
        print_warning(
            "Training interrupted by user (Ctrl+C). "
            "Attempting to save latest checkpoint…"
        )
        try:
            intr_result = save_training_checkpoint(
                checkpoint_type = "latest",
                model           = model,
                optimizer       = optimizer,
                train_config    = train_config,
                model_config    = model_config,
                iteration       = iteration + 1,  # type: ignore[name-defined]
                train_loss      = last_train_loss,
                val_loss        = last_val_loss,
                best_val_loss   = best_val_loss_seen,
                tokens_seen     = tokens_seen,
                scaler          = scaler,
                extra           = {
                    "phase": "Phase 4 Step 16",
                    "note":  "Checkpoint saved after keyboard interrupt.",
                },
            )
            append_jsonl_log(log_path, build_checkpoint_log_record(intr_result))
            latest_ckpt_saved = True
            print_success("Latest checkpoint saved after interruption.")
        except Exception as ckpt_exc:  # noqa: BLE001
            print_warning(
                f"Could not save checkpoint after interruption: {ckpt_exc}"
            )

    except ValidationError:
        raise

    # ------------------------------------------------------------------
    # 10. Final summary
    # ------------------------------------------------------------------
    elapsed_total  = time.monotonic() - start_time
    iters_done     = max_iters - start_iteration if not interrupted else tokens_seen // max(tokens_per_iter, 1)

    print_config_table(
        "Training Complete" if not interrupted else "Training Interrupted",
        {
            "start_iteration":      start_iteration,
            "iterations_completed": f"{iters_done if not interrupted else '(interrupted)'}",
            "final_iteration":      max_iters if not interrupted else "(interrupted)",
            "final_train_loss":     f"{last_train_loss:.4f}" if not math.isnan(last_train_loss) else "N/A",
            "final_val_loss":       f"{last_val_loss:.4f}" if last_val_loss is not None else "N/A",
            "best_val_loss_seen":   f"{best_val_loss_seen:.4f}" if best_val_loss_seen is not None else "N/A",
            "validation_runs":      validation_runs,
            "tokens_seen":          f"{tokens_seen:,}",
            "elapsed_seconds":      f"{elapsed_total:.1f}s",
            "device":               setup.device,
            "log_path":             make_relative_path(log_path),
            "latest_checkpoint":    latest_ckpt_path,
            "best_checkpoint":      best_ckpt_path,
            "resumed":              resumed_from_ckpt,
        },
    )

    if not interrupted:
        print_success(
            "Training loop with validation and checkpoints completed successfully."
        )

    print_warning(
        "Inference sampling is not implemented yet. It begins in Phase 5."
    )

    return {
        "iterations_completed":    iters_done,
        "start_iteration":         start_iteration,
        "final_iteration":         max_iters,
        "final_train_loss":        last_train_loss,
        "final_val_loss":          last_val_loss,
        "best_val_loss_seen":      best_val_loss_seen,
        "validation_runs":         validation_runs,
        "tokens_seen":             tokens_seen,
        "elapsed_seconds":         elapsed_total,
        "device":                  setup.device,
        "log_path":                make_relative_path(log_path),
        "latest_checkpoint_path":  latest_ckpt_path,
        "best_checkpoint_path":    best_ckpt_path,
        "resumed_from_checkpoint": resumed_from_ckpt,
        "interrupted":             interrupted,
    }


# ---------------------------------------------------------------------------
# ── STEP 15: VALIDATION LOOP COMPONENTS ──────────────────────────────────
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# ValidationResult dataclass
# ---------------------------------------------------------------------------


@dataclass
class ValidationResult:
    """Clean snapshot of one validation evaluation.

    Contains only plain Python values — no tensors, no model references.

    Attributes:
        iteration:           Training iteration at which validation was run.
        train_loss_estimate: Average loss over ``eval_iters`` training batches.
        val_loss:            Average loss over ``eval_iters`` validation batches.
        eval_iters:          Number of batches averaged for each estimate.
        elapsed_seconds:     Wall-clock seconds since training started.
        overfitting_warning: True if val_loss is significantly above train_loss.
        overfitting_message: Human-readable explanation of the warning state.
    """

    iteration: int
    train_loss_estimate: float
    val_loss: float
    eval_iters: int
    elapsed_seconds: float
    overfitting_warning: bool
    overfitting_message: str


# ---------------------------------------------------------------------------
# Eval config validation
# ---------------------------------------------------------------------------


def validate_eval_config(train_config: dict[str, Any]) -> None:
    """Validate validation-related fields in ``config/train_config.json``.

    Checks:
      - ``eval_interval``: must be a positive integer.
      - ``eval_iters``:    must be a positive integer.
      - ``log_interval``:  must be a positive integer.
      - ``overfitting_warning_enabled``: if present, must be bool.

    Args:
        train_config: Loaded training config dictionary.

    Raises:
        ValidationError: If any field is missing or invalid.
    """
    for key in ("eval_interval", "eval_iters", "log_interval"):
        val = train_config.get(key)
        if val is None:
            raise ValidationError(
                f"train_config.json: required field '{key}' is missing."
            )
        if not isinstance(val, int) or val <= 0:
            raise ValidationError(
                f"Invalid train_config.{key}: expected positive int, got {val!r}."
            )

    ow = train_config.get("overfitting_warning_enabled")
    if ow is not None and not isinstance(ow, bool):
        raise ValidationError(
            f"Invalid train_config.overfitting_warning_enabled: "
            f"expected bool, got {ow!r}."
        )


# ---------------------------------------------------------------------------
# Eval loss validation
# ---------------------------------------------------------------------------


def validate_eval_loss(loss, split: str, iteration: int) -> None:
    """Raise a clean error if an evaluation loss is non-finite.

    Args:
        loss:      Scalar loss tensor from a model forward pass.
        split:     ``"train"`` or ``"val"`` (used in the error message).
        iteration: Current training iteration (used in the error message).

    Raises:
        ValidationError: If ``loss`` is ``None``, non-scalar, ``NaN``, or ``Inf``.
    """
    if loss is None:
        raise ValidationError(
            f"Evaluation loss for split '{split}' is None at iteration {iteration}. "
            "Check the model forward pass and dataset."
        )
    if loss.ndim != 0:
        raise ValidationError(
            f"Evaluation loss for split '{split}' at iteration {iteration} "
            f"is not a scalar — shape {tuple(loss.shape)}."
        )
    if not torch.isfinite(loss).item():
        raise ValidationError(
            f"Validation loss for split '{split}' became NaN or Inf "
            f"at iteration {iteration}. "
            "Stop training and check data/model config.\n"
            "Tips: reduce learning_rate, run  python main.py --check-full-model."
        )


# ---------------------------------------------------------------------------
# Split loss estimator
# ---------------------------------------------------------------------------


def estimate_split_loss(
    *,
    model,
    split: str,
    setup: TrainingSetup,
    train_config: dict[str, Any],
    amp_summary: dict[str, Any],
    eval_iters: int | None = None,
) -> float:
    """Estimate average cross-entropy loss for one data split.

    Runs ``eval_iters`` forward passes under ``model.eval()`` and
    ``torch.no_grad()``.  No gradients are computed, no weights are
    modified, and no checkpoints are saved.

    Args:
        model:        Built ``LocalForgeSLM``.
        split:        ``"train"`` or ``"val"``.
        setup:        Populated :class:`TrainingSetup`.
        train_config: Training config dictionary.
        amp_summary:  AMP settings dict.
        eval_iters:   Number of batches to average.  Defaults to
                      ``train_config["eval_iters"]``.

    Returns:
        float: Mean cross-entropy loss over ``eval_iters`` batches.

    Raises:
        ValidationError:   If split is unknown, eval_iters <= 0, or loss
                           becomes non-finite.
        DataPipelineError: If batch loading fails.
    """
    ensure_torch_available()

    if split not in ("train", "val"):
        raise ValidationError(
            f"estimate_split_loss: unknown split '{split}'. "
            "Must be 'train' or 'val'."
        )

    n_iters = eval_iters if eval_iters is not None else int(train_config.get("eval_iters", 50))
    if n_iters <= 0:
        raise ValidationError(
            f"estimate_split_loss: eval_iters must be > 0, got {n_iters}."
        )

    # Preserve caller mode so we can restore it afterwards
    was_training = model.training
    model.eval()

    losses: list[float] = []

    with torch.no_grad():
        for _ in range(n_iters):
            x, y = get_batch(
                split,
                batch_size=setup.batch_size,
                block_size=setup.block_size,
                device=setup.device,
            )
            with get_amp_context(setup.device, amp_summary):
                _logits, loss = model(x, y)

            validate_eval_loss(loss, split, iteration=-1)
            losses.append(float(loss.detach().item()))

    # Restore previous mode
    if was_training:
        model.train()
    else:
        model.eval()

    return sum(losses) / len(losses)


# ---------------------------------------------------------------------------
# Overfitting warning
# ---------------------------------------------------------------------------


def detect_overfitting_warning(
    train_loss: float,
    val_loss: float,
    *,
    enabled: bool = True,
) -> tuple[bool, str]:
    """Check whether validation loss is significantly above training loss.

    Rules:
      - Warning fires when ``gap > 0.5`` **and** ``ratio > 1.25``.
      - Warning never fires when ``enabled=False`` or ``train_loss <= 0``.

    Args:
        train_loss: Estimated training loss.
        val_loss:   Estimated validation loss.
        enabled:    If ``False``, always returns ``(False, ...)``.

    Returns:
        tuple: ``(warning_bool, message_str)``.
    """
    if not enabled:
        return False, "Overfitting warning disabled by config."

    if train_loss <= 0:
        return False, "Train loss is too small for reliable ratio check."

    gap   = val_loss - train_loss
    ratio = val_loss / max(train_loss, 1e-8)

    if gap > 0.5 and ratio > 1.25:
        return (
            True,
            "Validation loss is much higher than train loss. "
            "The model may be overfitting or the validation split may be "
            "too different from the training split.",
        )

    return False, "No strong overfitting warning detected."


# ---------------------------------------------------------------------------
# Validation log record builder
# ---------------------------------------------------------------------------


def build_validation_log_record(
    *,
    iteration: int,
    train_loss_estimate: float,
    val_loss: float,
    elapsed_seconds: float,
    device: str,
    eval_iters: int,
    overfitting_warning: bool,
    overfitting_message: str,
) -> dict[str, Any]:
    """Build a lightweight JSONL record for one validation evaluation.

    Args:
        iteration:           Training step at which validation ran.
        train_loss_estimate: Average loss over eval_iters training batches.
        val_loss:            Average loss over eval_iters validation batches.
        elapsed_seconds:     Wall-clock seconds since training started.
        device:              Device string.
        eval_iters:          Number of batches averaged.
        overfitting_warning: Whether an overfitting warning was raised.
        overfitting_message: Human-readable warning message.

    Returns:
        dict: Record ready for :func:`append_jsonl_log`.
    """
    return {
        "type":                 "validation",
        "created_at":           datetime.now(tz=timezone.utc).isoformat(),
        "iteration":            iteration,
        "train_loss_estimate":  round(train_loss_estimate, 6),
        "val_loss":             round(val_loss, 6),
        "elapsed_seconds":      round(elapsed_seconds, 3),
        "device":               device,
        "eval_iters":           eval_iters,
        "overfitting_warning":  overfitting_warning,
        "overfitting_message":  overfitting_message,
    }


# ---------------------------------------------------------------------------
# Validation evaluation orchestrator
# ---------------------------------------------------------------------------


def run_validation_evaluation(
    *,
    model,
    setup: TrainingSetup,
    train_config: dict[str, Any],
    amp_summary: dict[str, Any],
    iteration: int,
    elapsed_seconds: float,
) -> ValidationResult:
    """Run one full validation evaluation pass.

    Estimates both training loss and validation loss, checks for
    overfitting, prints a summary table, and returns a
    :class:`ValidationResult`.

    Does NOT:
      - Call ``backward()``.
      - Call ``optimizer.step()``.
      - Save any checkpoint.
      - Modify model weights.

    Args:
        model:           Built ``LocalForgeSLM``.
        setup:           Populated :class:`TrainingSetup`.
        train_config:    Training config dictionary.
        amp_summary:     AMP settings dict.
        iteration:       Current training iteration (1-indexed for display).
        elapsed_seconds: Wall-clock seconds since training started.

    Returns:
        ValidationResult: Clean summary dataclass.

    Raises:
        ValidationError: If eval config is invalid or any loss is non-finite.
    """
    safe_print_step("validation", "🧪 Validation Evaluation")

    # Validate eval-related config fields
    validate_eval_config(train_config)

    eval_iters = int(train_config.get("eval_iters", 50))

    # Estimate train split loss
    train_loss_est = estimate_split_loss(
        model        = model,
        split        = "train",
        setup        = setup,
        train_config = train_config,
        amp_summary  = amp_summary,
        eval_iters   = eval_iters,
    )

    # Estimate validation split loss
    val_loss = estimate_split_loss(
        model        = model,
        split        = "val",
        setup        = setup,
        train_config = train_config,
        amp_summary  = amp_summary,
        eval_iters   = eval_iters,
    )

    # Overfitting check
    ow_enabled = bool(train_config.get("overfitting_warning_enabled", True))
    ow_flag, ow_msg = detect_overfitting_warning(
        train_loss_est, val_loss, enabled=ow_enabled
    )

    result = ValidationResult(
        iteration            = iteration,
        train_loss_estimate  = train_loss_est,
        val_loss             = val_loss,
        eval_iters           = eval_iters,
        elapsed_seconds      = elapsed_seconds,
        overfitting_warning  = ow_flag,
        overfitting_message  = ow_msg,
    )

    # Print summary table
    print_config_table(
        f"Validation @ iter {iteration}",
        {
            "iteration":            iteration,
            "train_loss_estimate":  f"{train_loss_est:.4f}",
            "val_loss":             f"{val_loss:.4f}",
            "eval_iters":           eval_iters,
            "elapsed_seconds":      f"{elapsed_seconds:.1f}s",
            "overfitting_warning":  ow_flag,
            "overfitting_message":  ow_msg,
        },
    )

    if ow_flag:
        print_warning(f"Overfitting warning: {ow_msg}")
    else:
        print_success("Validation evaluation completed successfully.")

    return result


# ---------------------------------------------------------------------------
# Validation-only readiness check (no training)
# ---------------------------------------------------------------------------


def run_validation_check() -> dict[str, Any]:
    """Verify that validation evaluation works without running any training.

    Performs a full training setup, then runs one validation evaluation
    at iteration 0.  No forward-backward training pass is performed.

    Returns:
        dict: Summary with keys ``train_loss_estimate``, ``val_loss``,
              ``eval_iters``, ``overfitting_warning``, ``overfitting_message``.

    Raises:
        ValidationError:   If config or PyTorch issues prevent evaluation.
        DataPipelineError: If shards are missing or inconsistent.
    """
    safe_print_step("validation", "🧪 Validation Readiness Check")

    # Build training setup (same as training, but we never call train_single_iteration)
    model, _optimizer, setup, extra = build_training_setup()
    train_config = load_train_config()
    validate_eval_config(train_config)

    val_result = run_validation_evaluation(
        model           = model,
        setup           = setup,
        train_config    = train_config,
        amp_summary     = extra["amp_summary"],
        iteration       = 0,
        elapsed_seconds = 0.0,
    )

    print_success("Validation readiness check passed.")
    print_warning(
        "This command does not train and does not save checkpoints. "
        "Use  python main.py --mode train  to start a real training run."
    )

    return {
        "train_loss_estimate": val_result.train_loss_estimate,
        "val_loss":            val_result.val_loss,
        "eval_iters":          val_result.eval_iters,
        "overfitting_warning": val_result.overfitting_warning,
        "overfitting_message": val_result.overfitting_message,
    }


# ---------------------------------------------------------------------------
# ── STEP 16: RESUME TRAINING CHECK ───────────────────────────────────────
# ---------------------------------------------------------------------------


def run_resume_training_check() -> dict[str, Any]:
    """Verify that resume training works without running any training updates.

    Loads the training setup, forces ``resume_from_checkpoint=True``, and
    calls :func:`maybe_resume_training`.  No ``backward()``, no optimizer
    step, no new checkpoint is saved.

    Returns:
        dict: Resume summary from :class:`~src.checkpoint.CheckpointLoadResult`.

    Raises:
        CheckpointError:   If the checkpoint file is missing or invalid.
        ValidationError:   If config or PyTorch issues prevent setup.
        DataPipelineError: If shards are missing.
    """
    from src.checkpoint import CheckpointError

    safe_print_step("validation", "💾 Resume Training Check")

    model, optimizer, setup, extra = build_training_setup()
    amp_summary = extra["amp_summary"]
    scaler = create_grad_scaler(setup.device, amp_summary)

    train_config = dict(load_train_config())   # shallow copy
    train_config["resume_from_checkpoint"] = True

    resume_result = maybe_resume_training(
        model        = model,
        optimizer    = optimizer,
        train_config = train_config,
        device       = setup.device,
        scaler       = scaler,
    )

    if resume_result is None:
        # maybe_resume_training returns None only if resume=False, but we
        # forced it True — this shouldn't happen; guard anyway.
        print_warning("Resume returned None unexpectedly.")
        return {}

    print_success("Resume training check passed.")
    print_warning(
        "This check loads checkpoint state but does not continue training. "
        "Use  python main.py --resume-training  to start a real resume run."
    )

    return {
        "checkpoint_path": resume_result.checkpoint_path,
        "iteration":       resume_result.iteration,
        "next_iteration":  resume_result.next_iteration,
        "train_loss":      resume_result.train_loss,
        "val_loss":        resume_result.val_loss,
        "best_val_loss":   resume_result.best_val_loss,
        "tokens_seen":     resume_result.tokens_seen,
    }


# ---------------------------------------------------------------------------
# Module entry point  (Step 16 — updated with --resume-check / --resume)
# ---------------------------------------------------------------------------


def main() -> int:
    """Entry point for  python -m src.train.

    Supports:
        python -m src.train                       full training loop
        python -m src.train --setup-only          setup check only
        python -m src.train --validate-only       validation check only
        python -m src.train --resume-check        resume training check
        python -m src.train --max-iters N         run N training iterations
        python -m src.train --max-iters N --resume  resume and train to iter N

    Returns:
        int: 0 on success, 1 on error.
    """
    import argparse
    from src.errors import format_exception_message
    from src.checkpoint import CheckpointError

    parser = argparse.ArgumentParser(
        prog="python -m src.train",
        description="ForgeMind Studio — NanoText-Core Training",
    )
    parser.add_argument(
        "--setup-only",
        action="store_true",
        dest="setup_only",
        help="run training setup check only (no backward pass)",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        dest="validate_only",
        help="run validation readiness check only (no training)",
    )
    parser.add_argument(
        "--resume-check",
        action="store_true",
        dest="resume_check",
        help="run resume training check (loads checkpoint, no training)",
    )
    parser.add_argument(
        "--max-iters",
        type=int,
        default=None,
        metavar="N",
        dest="max_iters",
        help="override max training iterations",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        dest="resume",
        help="force resume training from configured checkpoint",
    )
    args = parser.parse_args()

    try:
        if args.setup_only:
            run_training_setup_check()
        elif args.validate_only:
            run_validation_check()
        elif args.resume_check:
            run_resume_training_check()
        else:
            run_training_loop(
                max_iters_override=args.max_iters,
                force_resume=args.resume,
            )
        return 0
    except KeyboardInterrupt:
        print("\n[Interrupted by user]")
        return 1
    except (ValidationError, DataPipelineError, ModelShapeError, CheckpointError) as exc:
        print_error(
            format_exception_message(exc),
            tip="Fix the issue above and retry.",
        )
        return 1
    except Exception as exc:  # noqa: BLE001
        print_error(
            format_exception_message(exc),
            tip="Run with --debug for the full traceback.",
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
