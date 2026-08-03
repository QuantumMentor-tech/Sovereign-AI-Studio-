"""
ForgeMind Studio — inference.py

Phase 5, Steps 17–20: Local Inference Setup, Generation, Sampling, and Streaming.

Step 17 — setup: loads tokenizer, checkpoint, builds model, encodes prompt,
           runs forward logits check (no token generation).

Step 18 — generation: greedy autoregressive token loop, EOS stop, decode.

Step 19 — sampling: temperature, top-k, top-p, repetition penalty,
           multinomial sampling, random seed control.

Step 20 — streaming: token-by-token output, typewriter delay,
           interactive local prompt loop.

What this module does NOT do (future phases):
  - Chat memory / conversation history
  - Persona / system prompts
  - Prompt templates

Run directly:
    python -m src.inference                  run mode from sample_config
    python -m src.inference --check          run setup check only (no generation)
    python -m src.inference --generate       run one-shot sampled generation
    python -m src.inference --interactive    start interactive prompt mode
    python -m src.inference --sample-mode    run mode from sample_config
    python -m src.inference --greedy         run original greedy generation
"""

from __future__ import annotations

import sys
import time
from contextlib import nullcontext
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Callable

from src.config_loader import load_sample_config, load_model_config
from src.console import (
    print_config_table,
    print_error,
    print_info,
    print_success,
    print_warning,
    safe_print_step,
)
from src.errors import CheckpointError, ModelShapeError, ValidationError
from src.model import (
    LocalForgeSLM,
    load_local_forge_config,
    count_trainable_parameters,
    format_parameter_count,
)
from src.paths import PROJECT_ROOT
from src.tokenizer_io import load_tokenizer, encode_text

# ---------------------------------------------------------------------------
# Safe PyTorch import
# ---------------------------------------------------------------------------

try:
    import torch
except ImportError:
    torch = None  # type: ignore[assignment]

# ---------------------------------------------------------------------------
# Safe safetensors import
# ---------------------------------------------------------------------------

try:
    from safetensors.torch import load_file as load_safetensors_file  # type: ignore[import]
except ImportError:
    load_safetensors_file = None  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------


@dataclass
class InferenceSetup:
    """Clean, JSON-friendly summary of inference readiness.

    All paths are relative strings — never absolute machine paths.
    The model and tokenizer objects are NOT stored here.

    Attributes:
        device:               Resolved compute device string.
        checkpoint_path:      Relative path to the loaded checkpoint.
        checkpoint_format:    ``"pt"`` or ``"safetensors"``.
        tokenizer_path:       Relative path to the tokenizer JSON.
        prompt:               Original prompt string.
        prompt_token_count:   Number of tokens in the encoded prompt.
        context_token_count:  Number of tokens fed to the model (after crop).
        block_size:           Model's maximum context window.
        vocab_size:           Model's vocabulary size.
        trainable_parameters: Exact trainable parameter count.
    """

    device: str
    checkpoint_path: str
    checkpoint_format: str
    tokenizer_path: str
    prompt: str
    prompt_token_count: int
    context_token_count: int
    block_size: int
    vocab_size: int
    trainable_parameters: int


@dataclass
class InferenceForwardResult:
    """Clean summary from the forward-only logits readiness check.

    Does NOT store full logits values.

    Attributes:
        input_shape:             Shape of the context tensor ``[1, T]``.
        logits_shape:            Shape of the full logits ``[1, T, vocab_size]``.
        last_token_logits_shape: Shape of the final-token logits ``[1, vocab_size]``.
        logits_has_nan:          Whether any NaN values were found in logits.
        logits_has_inf:          Whether any Inf values were found in logits.
        passed:                  True if logits are finite and shapes are correct.
    """

    input_shape: tuple[int, int]
    logits_shape: tuple[int, int, int]
    last_token_logits_shape: tuple[int, int]
    logits_has_nan: bool
    logits_has_inf: bool
    passed: bool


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
            "PyTorch is required for local inference but is not installed.\n"
            "Install dependencies with:  pip install -r requirements.txt"
        )


# ---------------------------------------------------------------------------
# Path helpers
# ---------------------------------------------------------------------------


def make_relative_path(path: Path) -> str:
    """Return a POSIX-style relative path string anchored at PROJECT_ROOT.

    Args:
        path: Absolute or relative ``Path`` object.

    Returns:
        str: Relative POSIX path string, or ``str(path)`` as fallback.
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
        ValidationError: If the path is absolute (not portable).
    """
    p = Path(relative_path)
    if p.is_absolute():
        raise ValidationError(
            f"Absolute paths are not allowed in inference config. Found: {p}\n"
            "Use a relative path such as 'checkpoints/latest.pt'."
        )
    return (PROJECT_ROOT / p).resolve()


# ---------------------------------------------------------------------------
# Sample config validation
# ---------------------------------------------------------------------------


def validate_sample_config(sample_config: dict[str, Any]) -> None:
    """Validate all required fields in ``config/sample_config.json``.

    Sampling-related fields are validated here for correctness even though
    they are not used for generation in Step 17.

    Args:
        sample_config: Dictionary loaded from ``sample_config.json``.

    Raises:
        ValidationError: If any field is missing or invalid.
    """
    # checkpoint_path — relative, .pt or .safetensors
    ckpt = sample_config.get("checkpoint_path")
    if not isinstance(ckpt, str) or not ckpt:
        raise ValidationError(
            "Invalid sample_config.checkpoint_path: expected non-empty relative string."
        )
    if Path(ckpt).is_absolute():
        raise ValidationError(
            f"Invalid sample_config.checkpoint_path: must be relative, got '{ckpt}'."
        )
    if not (ckpt.endswith(".pt") or ckpt.endswith(".safetensors")):
        raise ValidationError(
            f"Invalid sample_config.checkpoint_path: must end with .pt or .safetensors, "
            f"got '{ckpt}'."
        )

    # tokenizer_path — relative, .json
    tok = sample_config.get("tokenizer_path")
    if not isinstance(tok, str) or not tok:
        raise ValidationError(
            "Invalid sample_config.tokenizer_path: expected non-empty relative string."
        )
    if Path(tok).is_absolute():
        raise ValidationError(
            f"Invalid sample_config.tokenizer_path: must be relative, got '{tok}'."
        )
    if not tok.endswith(".json"):
        raise ValidationError(
            f"Invalid sample_config.tokenizer_path: must end with .json, got '{tok}'."
        )

    # prompt — non-empty string
    prompt = sample_config.get("prompt")
    if not isinstance(prompt, str):
        raise ValidationError(
            "Invalid sample_config.prompt: expected a string."
        )
    if not prompt.strip():
        raise ValidationError(
            "Invalid sample_config.prompt: prompt must not be empty."
        )

    # interactive_mode — bool
    im = sample_config.get("interactive_mode")
    if not isinstance(im, bool):
        raise ValidationError(
            f"Invalid sample_config.interactive_mode: expected bool, got {im!r}."
        )

    # max_new_tokens — int > 0
    mnt = sample_config.get("max_new_tokens")
    if not isinstance(mnt, int) or mnt <= 0:
        raise ValidationError(
            f"Invalid sample_config.max_new_tokens: expected positive int, got {mnt!r}."
        )

    # temperature — float or int > 0
    temp = sample_config.get("temperature")
    if temp is None or not isinstance(temp, (int, float)) or float(temp) <= 0:
        raise ValidationError(
            f"Invalid sample_config.temperature: expected value greater than 0, got {temp!r}."
        )

    # top_k — int > 0 or null
    top_k = sample_config.get("top_k")
    if top_k is not None:
        if not isinstance(top_k, int) or top_k <= 0:
            raise ValidationError(
                f"Invalid sample_config.top_k: expected positive int or null, got {top_k!r}."
            )

    # top_p — float/int in (0, 1]
    top_p = sample_config.get("top_p")
    if top_p is None or not isinstance(top_p, (int, float)):
        raise ValidationError(
            f"Invalid sample_config.top_p: expected float in (0, 1], got {top_p!r}."
        )
    if not (0 < float(top_p) <= 1.0):
        raise ValidationError(
            f"Invalid sample_config.top_p: must be in (0, 1], got {top_p}."
        )

    # repetition_penalty — float/int > 0
    rp = sample_config.get("repetition_penalty")
    if rp is None or not isinstance(rp, (int, float)) or float(rp) <= 0:
        raise ValidationError(
            f"Invalid sample_config.repetition_penalty: expected value > 0, got {rp!r}."
        )

    # stream_output — bool
    so = sample_config.get("stream_output")
    if not isinstance(so, bool):
        raise ValidationError(
            f"Invalid sample_config.stream_output: expected bool, got {so!r}."
        )

    # typewriter_delay_seconds — float/int >= 0
    tds = sample_config.get("typewriter_delay_seconds")
    if tds is None or not isinstance(tds, (int, float)) or float(tds) < 0:
        raise ValidationError(
            f"Invalid sample_config.typewriter_delay_seconds: expected value >= 0, got {tds!r}."
        )

    # device_preference — one of auto/cuda/mps/cpu
    dp = sample_config.get("device_preference")
    if dp not in ("auto", "cuda", "mps", "cpu"):
        raise ValidationError(
            f"Invalid sample_config.device_preference: must be 'auto', 'cuda', 'mps', or 'cpu', "
            f"got {dp!r}."
        )

    # use_amp_for_inference — bool
    uamp = sample_config.get("use_amp_for_inference")
    if not isinstance(uamp, bool):
        raise ValidationError(
            f"Invalid sample_config.use_amp_for_inference: expected bool, got {uamp!r}."
        )

    # context_window_crop — bool
    cwc = sample_config.get("context_window_crop")
    if not isinstance(cwc, bool):
        raise ValidationError(
            f"Invalid sample_config.context_window_crop: expected bool, got {cwc!r}."
        )

    # stop_on_eos — bool
    soe = sample_config.get("stop_on_eos")
    if not isinstance(soe, bool):
        raise ValidationError(
            f"Invalid sample_config.stop_on_eos: expected bool, got {soe!r}."
        )

    # eos_token / bos_token — string
    for key in ("eos_token", "bos_token"):
        val = sample_config.get(key)
        if not isinstance(val, str):
            raise ValidationError(
                f"Invalid sample_config.{key}: expected string, got {val!r}."
            )

    # random_seed — int >= 0
    rs = sample_config.get("random_seed")
    if not isinstance(rs, int) or rs < 0:
        raise ValidationError(
            f"Invalid sample_config.random_seed: expected non-negative int, got {rs!r}."
        )


# ---------------------------------------------------------------------------
# Device resolution
# ---------------------------------------------------------------------------


def resolve_inference_device(device_preference: str = "auto") -> str:
    """Resolve the compute device for inference.

    Priority: CUDA → MPS → CPU.  Unavailable devices fall back to CPU
    with a warning instead of crashing.

    Args:
        device_preference: One of ``"auto"``, ``"cuda"``, ``"mps"``, ``"cpu"``.

    Returns:
        str: One of ``"cuda"``, ``"mps"``, or ``"cpu"``.

    Raises:
        ValidationError: If PyTorch is unavailable or preference is unknown.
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

    if pref == "auto":
        if torch.cuda.is_available():
            return "cuda"
        mps_ok = (
            hasattr(torch.backends, "mps")
            and torch.backends.mps.is_available()
        )
        if mps_ok:
            return "mps"
        return "cpu"

    raise ValidationError(
        f"Invalid device_preference '{device_preference}'. "
        "Must be 'auto', 'cuda', 'mps', or 'cpu'."
    )


# ---------------------------------------------------------------------------
# AMP context for inference
# ---------------------------------------------------------------------------


def get_inference_amp_context(device: str, use_amp_for_inference: bool):
    """Return the appropriate context manager for an inference forward pass.

    Args:
        device:               Resolved device string.
        use_amp_for_inference: Whether to enable AMP.

    Returns:
        Context manager (``torch.autocast`` or ``nullcontext``).

    Raises:
        ValidationError: If PyTorch is not available.
    """
    ensure_torch_available()

    if not use_amp_for_inference:
        return nullcontext()

    if device == "cuda":
        return torch.autocast(device_type="cuda", dtype=torch.float16)

    # AMP not supported on CPU or MPS in this project version
    print_warning(
        f"AMP inference is disabled on device '{device}' in this project version. "
        "Using full precision."
    )
    return nullcontext()


# ---------------------------------------------------------------------------
# Checkpoint format resolution
# ---------------------------------------------------------------------------


def resolve_checkpoint_format(checkpoint_path: Path) -> str:
    """Return the checkpoint format string based on the file extension.

    Args:
        checkpoint_path: Path to the checkpoint file.

    Returns:
        str: ``"pt"`` or ``"safetensors"``.

    Raises:
        CheckpointError: If the extension is unrecognised.
    """
    suffix = checkpoint_path.suffix.lower()
    if suffix == ".pt":
        return "pt"
    if suffix == ".safetensors":
        return "safetensors"
    raise CheckpointError(
        f"Unrecognised checkpoint format '{suffix}'. "
        "Must be '.pt' or '.safetensors'."
    )


# ---------------------------------------------------------------------------
# State dict loaders
# ---------------------------------------------------------------------------


def load_pt_model_state(
    checkpoint_path: Path,
    map_location: str = "cpu",
) -> dict[str, Any]:
    """Load model weights from a ``.pt`` checkpoint file.

    Supports both full training checkpoints (with ``model_state_dict`` key)
    and raw model-only state dicts.

    Args:
        checkpoint_path: Absolute path to the ``.pt`` file.
        map_location:    Device string for ``torch.load`` (default ``"cpu"``).

    Returns:
        dict: Model state dict ready for ``model.load_state_dict()``.

    Raises:
        CheckpointError: If file is missing, unreadable, or incompatible.
    """
    ensure_torch_available()

    if not checkpoint_path.exists():
        raise CheckpointError(
            f"Checkpoint not found: '{make_relative_path(checkpoint_path)}'\n"
            "Train first:  python main.py --mode train --train-iters 2"
        )
    if not checkpoint_path.is_file():
        raise CheckpointError(
            f"Expected a file at '{make_relative_path(checkpoint_path)}', "
            "but found a directory."
        )

    try:
        payload = torch.load(checkpoint_path, map_location=map_location)
    except Exception as exc:
        raise CheckpointError(
            f"Failed to load checkpoint '{make_relative_path(checkpoint_path)}': {exc}"
        ) from exc

    if isinstance(payload, dict):
        if "model_state_dict" in payload:
            # Full training checkpoint from Phase 4
            return payload["model_state_dict"]
        # Assume it is already a raw state dict
        return payload

    raise CheckpointError(
        f"Checkpoint '{make_relative_path(checkpoint_path)}' has an unexpected "
        f"format (type: {type(payload).__name__}). "
        "Use a ForgeMind Studio .pt checkpoint or a raw model state dict."
    )


def load_safetensors_model_state(checkpoint_path: Path) -> dict[str, Any]:
    """Load model weights from a ``.safetensors`` file (model-state only).

    Args:
        checkpoint_path: Absolute path to the ``.safetensors`` file.

    Returns:
        dict: Model state dict.

    Raises:
        CheckpointError: If the library is unavailable, file is missing, or
                         loading fails.
    """
    if load_safetensors_file is None:
        raise CheckpointError(
            "The 'safetensors' library is not installed. "
            "Use a .pt checkpoint instead, or install:\n"
            "  pip install safetensors"
        )

    if not checkpoint_path.exists():
        raise CheckpointError(
            f"Safetensors checkpoint not found: "
            f"'{make_relative_path(checkpoint_path)}'\n"
            "Train first:  python main.py --mode train --train-iters 2"
        )
    if not checkpoint_path.is_file():
        raise CheckpointError(
            f"Expected a file at '{make_relative_path(checkpoint_path)}'."
        )

    try:
        return load_safetensors_file(str(checkpoint_path))
    except Exception as exc:
        raise CheckpointError(
            f"Failed to load safetensors checkpoint "
            f"'{make_relative_path(checkpoint_path)}': {exc}"
        ) from exc


# ---------------------------------------------------------------------------
# State dict key cleaner
# ---------------------------------------------------------------------------


def clean_state_dict_keys(state_dict: dict[str, Any]) -> dict[str, Any]:
    """Remove known wrapper prefixes from state dict keys.

    Handles:
      - ``_orig_mod.`` — prefix added by ``torch.compile``
      - ``module.``    — prefix added by ``DataParallel``

    Args:
        state_dict: Raw state dict loaded from a checkpoint.

    Returns:
        dict: Cleaned state dict with prefixes removed.
    """
    cleaned: dict[str, Any] = {}
    for key, value in state_dict.items():
        if key.startswith("_orig_mod."):
            key = key[len("_orig_mod."):]
        elif key.startswith("module."):
            key = key[len("module."):]
        cleaned[key] = value
    return cleaned


# ---------------------------------------------------------------------------
# Model builder
# ---------------------------------------------------------------------------


def build_inference_model(device: str):
    """Build a fresh ``LocalForgeSLM`` and move it to the target device.

    Checkpoint weights are NOT loaded here — see
    :func:`load_model_weights_for_inference`.

    Args:
        device: Resolved device string.

    Returns:
        tuple: ``(model, config)``

    Raises:
        ValidationError: If PyTorch is unavailable or config is invalid.
    """
    ensure_torch_available()
    config = load_local_forge_config()
    model = LocalForgeSLM(config)
    model.to(device)
    return model, config


# ---------------------------------------------------------------------------
# Checkpoint weights loader for inference
# ---------------------------------------------------------------------------


def load_model_weights_for_inference(
    model,
    checkpoint_path: Path,
    device: str,
) -> str:
    """Load checkpoint weights into the model for inference.

    Steps:
      1. Resolve checkpoint format.
      2. Load the state dict (model-only).
      3. Clean wrapper prefixes from keys.
      4. Load into model with strict checking.
      5. Move model to device and set to eval mode.

    Args:
        model:            Fresh ``LocalForgeSLM`` (no checkpoint yet).
        checkpoint_path:  Absolute path to the checkpoint file.
        device:           Resolved device string.

    Returns:
        str: Checkpoint format (``"pt"`` or ``"safetensors"``).

    Raises:
        CheckpointError: If loading fails or keys are missing/unexpected.
    """
    fmt = resolve_checkpoint_format(checkpoint_path)

    # MPS: load on CPU first, then move to MPS to avoid compatibility issues
    load_device = "cpu" if device == "mps" else device

    if fmt == "pt":
        state_dict = load_pt_model_state(checkpoint_path, map_location=load_device)
    else:
        state_dict = load_safetensors_model_state(checkpoint_path)

    state_dict = clean_state_dict_keys(state_dict)

    missing, unexpected = model.load_state_dict(state_dict, strict=False)

    if missing:
        raise CheckpointError(
            f"Model is missing {len(missing)} key(s) from checkpoint:\n"
            + "\n".join(f"  {k}" for k in missing[:10])
            + ("\n  ..." if len(missing) > 10 else "")
            + "\n\nThe model architecture may have changed since the checkpoint was saved."
        )

    if unexpected:
        raise CheckpointError(
            f"Checkpoint has {len(unexpected)} unexpected key(s) not in model:\n"
            + "\n".join(f"  {k}" for k in unexpected[:10])
            + ("\n  ..." if len(unexpected) > 10 else "")
            + "\n\nUse a checkpoint that matches the current model_config.json."
        )

    model.to(device)
    model.eval()
    return fmt


# ---------------------------------------------------------------------------
# Prompt encoding
# ---------------------------------------------------------------------------


def encode_prompt_for_inference(
    prompt: str,
    tokenizer_path: Path,
    *,
    add_bos: bool = False,
) -> list[int]:
    """Encode a prompt string into token IDs using the local BPE tokenizer.

    Args:
        prompt:         Non-empty prompt string.
        tokenizer_path: Absolute path to the tokenizer JSON file.
        add_bos:        If True, prepend the BOS token (reserved for Step 18).

    Returns:
        list[int]: Token ID sequence (non-empty).

    Raises:
        ValidationError:   If prompt is empty.
        DataPipelineError: If tokenizer loading or encoding fails.
    """
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValidationError(
            "Prompt must be a non-empty string. "
            "Update 'prompt' in config/sample_config.json."
        )

    tokenizer = load_tokenizer(tokenizer_path)
    token_ids = encode_text(tokenizer, prompt)

    if not token_ids:
        raise ValidationError(
            "Tokenizer produced zero token IDs for the given prompt. "
            "Check that the tokenizer was trained and that the prompt is valid."
        )

    return token_ids


# ---------------------------------------------------------------------------
# Context tensor builder
# ---------------------------------------------------------------------------


def prepare_context_tensor(
    token_ids: list[int],
    *,
    config,
    device: str,
    context_window_crop: bool = True,
):
    """Convert token IDs into a model input tensor, cropping if necessary.

    Args:
        token_ids:            List of integer token IDs from the prompt.
        config:               Validated ``LocalForgeConfig``.
        device:               Resolved device string.
        context_window_crop:  If True, crop excess tokens from the left.

    Returns:
        Tensor: Shape ``[1, T]`` where T <= config.block_size.

    Raises:
        ValidationError:   If token_ids is empty or contains invalid IDs.
        ModelShapeError:   If tokens exceed block_size and crop is disabled.
    """
    ensure_torch_available()

    if not token_ids:
        raise ValidationError("token_ids must not be empty.")

    # Validate token ID range
    for i, tid in enumerate(token_ids):
        if not isinstance(tid, int) or tid < 0:
            raise ValidationError(
                f"token_ids[{i}] = {tid!r} is invalid. "
                "All token IDs must be non-negative integers."
            )
        if tid >= config.vocab_size:
            raise ValidationError(
                f"token_ids[{i}] = {tid} is out of range "
                f"(vocab_size = {config.vocab_size}). "
                "The tokenizer and model config may be mismatched. "
                "Re-run prepare-data and retrain."
            )

    idx = torch.tensor([token_ids], dtype=torch.long, device=device)
    # idx: [1, T]

    if idx.shape[1] > config.block_size:
        if context_window_crop:
            # Crop from the left — keep the most recent tokens
            idx = idx[:, -config.block_size:]
        else:
            raise ModelShapeError(
                f"Prompt has {idx.shape[1]} tokens but block_size is "
                f"{config.block_size}. "
                "Enable context_window_crop in config/sample_config.json, "
                "or use a shorter prompt."
            )

    return idx


# ---------------------------------------------------------------------------
# Forward logits check
# ---------------------------------------------------------------------------


def run_forward_logits_check(
    *,
    model,
    idx,
    config,
    device: str,
    use_amp_for_inference: bool,
) -> InferenceForwardResult:
    """Run one forward pass and check logits shape and numerical health.

    Does NOT sample the next token. Does NOT call backward.

    Args:
        model:                 ``LocalForgeSLM`` in eval mode.
        idx:                   Context tensor of shape ``[1, T]``.
        config:                ``LocalForgeConfig``.
        device:                Resolved device string.
        use_amp_for_inference: Whether to wrap the forward pass in AMP.

    Returns:
        InferenceForwardResult: Shape and health summary.

    Raises:
        ValidationError:  If PyTorch is unavailable or shapes are wrong.
        ModelShapeError:  If logits shape is unexpected.
    """
    ensure_torch_available()

    model.eval()

    with torch.no_grad():
        with get_inference_amp_context(device, use_amp_for_inference):
            logits, loss = model(idx, targets=None)

    # loss must be None (no targets provided)
    if loss is not None:
        raise ValidationError(
            "Expected loss to be None during inference (no targets), "
            f"but got {type(loss).__name__}."
        )

    # Input shape
    if idx.ndim != 2:
        raise ValidationError(
            f"Context tensor must be 2D [1, T], got ndim={idx.ndim}."
        )

    # Logits shape
    if logits.ndim != 3:
        raise ModelShapeError(
            f"Expected 3D logits [1, T, vocab_size], got ndim={logits.ndim}."
        )

    B, T, V = logits.shape
    if B != 1 or T != idx.shape[1] or V != config.vocab_size:
        raise ModelShapeError(
            f"Logits shape mismatch: expected (1, {idx.shape[1]}, {config.vocab_size}), "
            f"got {tuple(logits.shape)}."
        )

    # Last-token logits
    last_token_logits = logits[:, -1, :]   # [1, vocab_size]
    if last_token_logits.shape != (1, config.vocab_size):
        raise ModelShapeError(
            f"Last-token logits shape should be (1, {config.vocab_size}), "
            f"got {tuple(last_token_logits.shape)}."
        )

    has_nan = bool(torch.isnan(logits).any().item())
    has_inf = bool(torch.isinf(logits).any().item())
    passed  = (not has_nan) and (not has_inf)

    return InferenceForwardResult(
        input_shape             = tuple(idx.shape),          # type: ignore[arg-type]
        logits_shape            = tuple(logits.shape),        # type: ignore[arg-type]
        last_token_logits_shape = tuple(last_token_logits.shape),  # type: ignore[arg-type]
        logits_has_nan          = has_nan,
        logits_has_inf          = has_inf,
        passed                  = passed,
    )


# ---------------------------------------------------------------------------
# Summary builder
# ---------------------------------------------------------------------------


def get_inference_summary(
    setup: InferenceSetup,
    forward_result: InferenceForwardResult,
) -> dict[str, Any]:
    """Return a JSON-friendly summary of inference readiness.

    Args:
        setup:          Populated :class:`InferenceSetup`.
        forward_result: Populated :class:`InferenceForwardResult`.

    Returns:
        dict: Combined summary (no logits, no weights, no raw payload).
    """
    return {
        "device":                   setup.device,
        "checkpoint_path":          setup.checkpoint_path,
        "checkpoint_format":        setup.checkpoint_format,
        "tokenizer_path":           setup.tokenizer_path,
        "prompt_token_count":       setup.prompt_token_count,
        "context_token_count":      setup.context_token_count,
        "block_size":               setup.block_size,
        "vocab_size":               setup.vocab_size,
        "trainable_parameters":     setup.trainable_parameters,
        "input_shape":              setup.context_token_count,
        "logits_shape":             list(forward_result.logits_shape),
        "last_token_logits_shape":  list(forward_result.last_token_logits_shape),
        "logits_has_nan":           forward_result.logits_has_nan,
        "logits_has_inf":           forward_result.logits_has_inf,
        "passed":                   forward_result.passed,
    }


# ---------------------------------------------------------------------------
# Dashboard printer
# ---------------------------------------------------------------------------


def print_inference_dashboard(
    setup: InferenceSetup,
    forward_result: InferenceForwardResult,
) -> None:
    """Print three Rich tables summarising inference readiness.

    Tables:
      1. Inference Setup
      2. Prompt Readiness
      3. Forward Logits Check

    Args:
        setup:          Populated :class:`InferenceSetup`.
        forward_result: Populated :class:`InferenceForwardResult`.
    """
    # Table 1 — Inference Setup
    print_config_table(
        "Inference Setup",
        {
            "device":               setup.device,
            "checkpoint_path":      setup.checkpoint_path,
            "checkpoint_format":    setup.checkpoint_format,
            "tokenizer_path":       setup.tokenizer_path,
            "block_size":           setup.block_size,
            "vocab_size":           setup.vocab_size,
            "trainable_parameters": format_parameter_count(setup.trainable_parameters),
        },
    )

    # Table 2 — Prompt Readiness
    cropped = setup.prompt_token_count != setup.context_token_count
    print_config_table(
        "Prompt Readiness",
        {
            "prompt_token_count":   setup.prompt_token_count,
            "context_tokens":       setup.context_token_count,
            "context_cropped":      cropped,
            "input_shape":          f"[1, {setup.context_token_count}]",
        },
    )

    # Table 3 — Forward Logits Check
    print_config_table(
        "Forward Logits Check",
        {
            "logits_shape":             str(list(forward_result.logits_shape)),
            "last_token_logits_shape":  str(list(forward_result.last_token_logits_shape)),
            "logits_has_nan":           forward_result.logits_has_nan,
            "logits_has_inf":           forward_result.logits_has_inf,
            "passed":                   forward_result.passed,
        },
    )


# ---------------------------------------------------------------------------
# Main inference setup check
# ---------------------------------------------------------------------------


def run_inference_setup_check() -> dict[str, Any]:
    """Run the full inference setup readiness check.

    Steps:
      1.  Ensure PyTorch is available.
      2.  Load and validate ``config/sample_config.json``.
      3.  Resolve inference device.
      4.  Resolve checkpoint path.
      5.  Resolve tokenizer path and verify file exists.
      6.  Build ``LocalForgeSLM`` (no weights yet).
      7.  Load checkpoint weights into model.
      8.  Encode prompt into token IDs.
      9.  Prepare context tensor (with optional cropping).
      10. Run forward-only logits check.
      11. Build and print inference dashboard.

    Returns:
        dict: Full inference summary (no tensors, no weights).

    Raises:
        ValidationError:   If config or prompt is invalid.
        CheckpointError:   If checkpoint is missing or incompatible.
        ModelShapeError:   If logits shape is wrong or contains NaN/Inf.
    """
    safe_print_step("inference", "💬 Local Inference Setup Check")

    # 1. PyTorch
    ensure_torch_available()

    # 2. Sample config
    safe_print_step("inference", "Loading and validating sample config…")
    sample_config = load_sample_config()
    validate_sample_config(sample_config)

    # 3. Device
    device = resolve_inference_device(
        str(sample_config.get("device_preference", "auto"))
    )
    print_info(f"Inference device resolved: {device}")

    # 4. Checkpoint path
    ckpt_rel  = str(sample_config["checkpoint_path"])
    ckpt_path = resolve_project_path(ckpt_rel)

    # 5. Tokenizer path
    tok_rel  = str(sample_config["tokenizer_path"])
    tok_path = resolve_project_path(tok_rel)

    if not tok_path.exists():
        raise ValidationError(
            f"Tokenizer not found: '{tok_rel}'\n"
            "Run  python main.py --mode prepare-data  to train the tokenizer."
        )

    # 6. Build model (no weights)
    safe_print_step("model", "Building LocalForgeSLM…")
    model, config = build_inference_model(device)

    # 7. Load checkpoint weights
    safe_print_step("inference", f"Loading checkpoint: {ckpt_rel}")
    ckpt_fmt = load_model_weights_for_inference(model, ckpt_path, device)
    print_info(f"Checkpoint loaded ({ckpt_fmt} format).")

    # 8. Encode prompt
    safe_print_step("inference", "Encoding prompt…")
    prompt = str(sample_config["prompt"])
    token_ids = encode_prompt_for_inference(prompt, tok_path)
    prompt_token_count = len(token_ids)
    print_info(f"Prompt encoded: {prompt_token_count} tokens.")

    # 9. Prepare context tensor
    context_window_crop = bool(sample_config.get("context_window_crop", True))
    idx = prepare_context_tensor(
        token_ids,
        config              = config,
        device              = device,
        context_window_crop = context_window_crop,
    )
    context_token_count = int(idx.shape[1])

    # 10. Forward logits check
    safe_print_step("inference", "Running forward logits check…")
    use_amp = bool(sample_config.get("use_amp_for_inference", False))
    forward_result = run_forward_logits_check(
        model                 = model,
        idx                   = idx,
        config                = config,
        device                = device,
        use_amp_for_inference = use_amp,
    )

    # 11. Assemble InferenceSetup
    trainable_params = count_trainable_parameters(model)
    setup = InferenceSetup(
        device               = device,
        checkpoint_path      = ckpt_rel,
        checkpoint_format    = ckpt_fmt,
        tokenizer_path       = tok_rel,
        prompt               = prompt,
        prompt_token_count   = prompt_token_count,
        context_token_count  = context_token_count,
        block_size           = config.block_size,
        vocab_size           = config.vocab_size,
        trainable_parameters = trainable_params,
    )

    # Print dashboard
    print_inference_dashboard(setup, forward_result)

    if forward_result.passed:
        print_success(
            "Local inference setup check passed. "
            "Model weights, tokenizer, prompt encoding, and logits forward pass are ready."
        )
    else:
        raise ModelShapeError(
            "Forward logits check failed — logits contain NaN or Inf. "
            "Check model config and checkpoint. "
            "Run  python main.py --check-full-model  to verify model health."
        )

    print_warning(
        "Autoregressive generation and sampling are not implemented in Step 17. "
        "They begin in Phase 5, Step 18."
    )

    return get_inference_summary(setup, forward_result)


# ---------------------------------------------------------------------------
# ── STEP 18: AUTOREGRESSIVE GENERATION ───────────────────────────────────
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# GenerationResult dataclass
# ---------------------------------------------------------------------------


@dataclass
class GenerationResult:
    """Clean, JSON-friendly summary of one generation run.

    Attributes:
        prompt:                Original prompt string.
        generated_text:        Newly generated text (decoded from new tokens only).
        full_text:             Prompt plus generated continuation (fully decoded).
        prompt_token_count:    Number of tokens in the encoded prompt.
        generated_token_count: Number of newly generated tokens.
        total_token_count:     Prompt + generated token count.
        max_new_tokens:        Generation limit from config.
        stop_reason:           Why generation stopped:
                               ``"max_new_tokens"``, ``"eos_token"``,
                               ``"empty_generation"``, or ``"error"``.
        device:                Resolved device string.
        checkpoint_path:       Relative path to the loaded checkpoint.
        checkpoint_format:     ``"pt"`` or ``"safetensors"``.
        temperature:           Temperature used during generation.
        top_k:                 Top-k filter used (or ``None`` if disabled).
        top_p:                 Top-p nucleus filter used.
        repetition_penalty:    Repetition penalty used.
        sampling_strategy:     ``"sampling"`` or ``"greedy"``.
        random_seed:           Random seed used for sampling.
    """

    prompt: str
    generated_text: str
    full_text: str
    prompt_token_count: int
    generated_token_count: int
    total_token_count: int
    max_new_tokens: int
    stop_reason: str
    device: str
    checkpoint_path: str
    checkpoint_format: str
    temperature: float = 1.0
    top_k: int | None = None
    top_p: float = 1.0
    repetition_penalty: float = 1.0
    sampling_strategy: str = "sampling"
    random_seed: int = 1337
    stream_output: bool = False
    typewriter_delay_seconds: float = 0.0


# ---------------------------------------------------------------------------
# GenerationContext dataclass
# ---------------------------------------------------------------------------


@dataclass
class GenerationContext:
    """Runtime generation context — not JSON-logged.

    Holds live Python objects needed for the generation loop.
    Do not store logits or checkpoint payload here.

    Attributes:
        model:             ``LocalForgeSLM`` in eval mode.
        tokenizer:         Loaded tokenizer object.
        config:            Validated ``LocalForgeConfig``.
        sample_config:     Loaded sample config dictionary.
        device:            Resolved device string.
        checkpoint_path:   Relative checkpoint path string.
        checkpoint_format: ``"pt"`` or ``"safetensors"``.
    """

    model: Any
    tokenizer: Any
    config: Any
    sample_config: dict[str, Any]
    device: str
    checkpoint_path: str
    checkpoint_format: str


# ---------------------------------------------------------------------------
# Token ID lookup helper
# ---------------------------------------------------------------------------


def get_token_id_from_token(tokenizer, token: str) -> int | None:
    """Look up the integer ID for a special token string.

    Returns ``None`` silently if the token is absent from the vocabulary.

    Args:
        tokenizer: Loaded ``tokenizers.Tokenizer`` instance.
        token:     Special token string to look up.

    Returns:
        int: Token ID, or ``None`` if not found or token is empty.
    """
    if not isinstance(token, str) or not token.strip():
        return None
    try:
        return tokenizer.token_to_id(token)
    except Exception:  # noqa: BLE001
        return None


# ---------------------------------------------------------------------------
# Greedy next-token selector
# ---------------------------------------------------------------------------


def select_next_token_greedy(last_token_logits) -> int:
    """Select the next token using greedy argmax (highest-logit token wins).

    Does NOT apply softmax, temperature, top-k, top-p, or any sampling.

    Args:
        last_token_logits: Tensor of shape ``[1, vocab_size]``.

    Returns:
        int: Selected token ID.

    Raises:
        ValidationError: If shape is wrong or logits contain NaN / Inf.
    """
    ensure_torch_available()

    if last_token_logits.ndim != 2 or last_token_logits.shape[0] != 1:
        raise ValidationError(
            f"select_next_token_greedy expected logits shape [1, vocab_size], "
            f"got {tuple(last_token_logits.shape)}."
        )
    if torch.isnan(last_token_logits).any():
        raise ValidationError(
            "Logits contain NaN at token selection step. "
            "Check model config and checkpoint."
        )
    if torch.isinf(last_token_logits).any():
        raise ValidationError(
            "Logits contain Inf at token selection step. "
            "Check model config and checkpoint."
        )

    next_token = torch.argmax(last_token_logits, dim=-1)
    return int(next_token.item())


# ---------------------------------------------------------------------------
# Safe token ID decoder
# ---------------------------------------------------------------------------


def decode_token_ids_safe(token_ids: list[int], tokenizer=None) -> str:
    """Decode a list of token IDs into a text string.

    Args:
        token_ids: List of integer token IDs to decode.
        tokenizer: Optional pre-loaded tokenizer.  Loaded automatically
                   from ``sample_config["tokenizer_path"]`` if not provided.

    Returns:
        str: Decoded text.  Empty string if ``token_ids`` is empty.

    Raises:
        ValidationError: If decoding fails.
    """
    if not token_ids:
        return ""

    if tokenizer is None:
        sample_config = load_sample_config()
        tok_path = resolve_project_path(sample_config["tokenizer_path"])
        tokenizer = load_tokenizer(tok_path)

    try:
        decoded: str = tokenizer.decode(token_ids)
    except Exception as exc:
        raise ValidationError(
            f"Tokenizer failed to decode token IDs: {exc}"
        ) from exc

    return decoded


# ---------------------------------------------------------------------------
# Generation context builder
# ---------------------------------------------------------------------------


def build_generation_context() -> GenerationContext:
    """Build the full generation context: tokenizer, model, and config.

    Reuses all Step 17 functions.  Does not generate any text.

    Returns:
        GenerationContext: Live runtime objects for the generation loop.

    Raises:
        ValidationError:  On config or PyTorch issues.
        CheckpointError:  On checkpoint load failure.
        ModelShapeError:  On model construction issues.
    """
    safe_print_step("inference", "💬 Generation Context Setup")

    ensure_torch_available()

    sample_config = load_sample_config()
    validate_sample_config(sample_config)

    device = resolve_inference_device(
        str(sample_config.get("device_preference", "auto"))
    )
    print_info(f"Inference device: {device}")

    ckpt_rel  = str(sample_config["checkpoint_path"])
    ckpt_path = resolve_project_path(ckpt_rel)

    tok_rel  = str(sample_config["tokenizer_path"])
    tok_path = resolve_project_path(tok_rel)

    if not tok_path.exists():
        raise ValidationError(
            f"Tokenizer not found: '{tok_rel}'\n"
            "Run  python main.py --mode prepare-data  to train the tokenizer."
        )

    tokenizer = load_tokenizer(tok_path)
    model, config = build_inference_model(device)
    ckpt_fmt = load_model_weights_for_inference(model, ckpt_path, device)
    print_info(f"Checkpoint loaded ({ckpt_fmt}).")

    return GenerationContext(
        model             = model,
        tokenizer         = tokenizer,
        config            = config,
        sample_config     = sample_config,
        device            = device,
        checkpoint_path   = ckpt_rel,
        checkpoint_format = ckpt_fmt,
    )


# ---------------------------------------------------------------------------
# Per-step context crop
# ---------------------------------------------------------------------------


def crop_context_for_generation(idx, block_size: int):
    """Crop the context tensor to ``block_size`` tokens (left-trim).

    Args:
        idx:        Context tensor of shape ``[1, T]``.
        block_size: Maximum sequence length.

    Returns:
        Tensor: Shape ``[1, min(T, block_size)]``.

    Raises:
        ValidationError: If tensor is not 2D with batch size 1.
    """
    if idx.ndim != 2 or idx.shape[0] != 1:
        raise ValidationError(
            f"crop_context_for_generation expected tensor [1, T], "
            f"got {tuple(idx.shape)}."
        )
    if idx.shape[1] > block_size:
        return idx[:, -block_size:]
    return idx


# ---------------------------------------------------------------------------
# Greedy autoregressive generation loop
# ---------------------------------------------------------------------------


def generate_token_ids_greedy(
    *,
    model,
    tokenizer,
    config,
    sample_config: dict[str, Any],
    prompt_token_ids: list[int],
    device: str,
) -> tuple[list[int], str]:
    """Generate new token IDs using greedy autoregressive decoding.

    Each step: build context → crop → forward → argmax → append.
    Stops when ``max_new_tokens`` is reached or EOS appears.

    Does NOT apply temperature, top-k, top-p, repetition penalty, or
    multinomial sampling.

    Args:
        model:            ``LocalForgeSLM`` in eval mode.
        tokenizer:        Loaded tokenizer.
        config:           ``LocalForgeConfig``.
        sample_config:    Sample config dictionary.
        prompt_token_ids: Token IDs of the encoded prompt.
        device:           Resolved device string.

    Returns:
        tuple: ``(generated_token_ids, stop_reason)``

    Raises:
        ValidationError:  On invalid logits or token IDs.
        ModelShapeError:  If context exceeds block_size and crop is disabled.
    """
    ensure_torch_available()

    if not prompt_token_ids:
        raise ValidationError("prompt_token_ids must not be empty.")

    max_new_tokens      = int(sample_config.get("max_new_tokens", 120))
    context_window_crop = bool(sample_config.get("context_window_crop", True))
    stop_on_eos         = bool(sample_config.get("stop_on_eos", True))
    eos_token_str       = str(sample_config.get("eos_token", "<eos>"))
    use_amp             = bool(sample_config.get("use_amp_for_inference", False))

    eos_id = get_token_id_from_token(tokenizer, eos_token_str)

    all_token_ids: list[int]       = list(prompt_token_ids)
    generated_token_ids: list[int] = []

    model.eval()

    for _step in range(max_new_tokens):
        idx = torch.tensor([all_token_ids], dtype=torch.long, device=device)

        if context_window_crop:
            idx = crop_context_for_generation(idx, config.block_size)
        elif idx.shape[1] > config.block_size:
            raise ModelShapeError(
                f"Context length {idx.shape[1]} exceeds block_size "
                f"{config.block_size}. Enable context_window_crop in "
                "config/sample_config.json."
            )

        with torch.no_grad():
            with get_inference_amp_context(device, use_amp):
                logits, loss = model(idx, targets=None)

        if loss is not None:
            raise ValidationError(
                "Expected loss=None during generation (no targets provided)."
            )
        if logits.ndim != 3:
            raise ValidationError(
                f"Expected 3D logits during generation, got ndim={logits.ndim}."
            )

        last_token_logits = logits[:, -1, :]   # [1, vocab_size]
        next_token_id = select_next_token_greedy(last_token_logits)

        if not (0 <= next_token_id < config.vocab_size):
            raise ValidationError(
                f"Generated token ID {next_token_id} is out of range "
                f"[0, {config.vocab_size}). "
                "Check model config and checkpoint."
            )

        generated_token_ids.append(next_token_id)
        all_token_ids.append(next_token_id)

        if stop_on_eos and eos_id is not None and next_token_id == eos_id:
            return generated_token_ids, "eos_token"

    if not generated_token_ids:
        return generated_token_ids, "empty_generation"

    return generated_token_ids, "max_new_tokens"


# ---------------------------------------------------------------------------
# Public generation entry point
# ---------------------------------------------------------------------------


def run_basic_generation() -> dict[str, Any]:
    """Compatibility wrapper — delegates to :func:`run_sampled_generation`.

    Step 18 used greedy generation.  Step 19 upgrades to configurable
    sampling controls.  This function is kept so that any code that
    previously called ``run_basic_generation`` continues to work.

    Returns:
        dict: JSON-friendly generation result summary.
    """
    print_warning(
        "run_basic_generation now uses sampling controls from "
        "config/sample_config.json (Step 19 upgrade). "
        "Use  python -m src.inference --greedy  for the original greedy path."
    )
    return run_sampled_generation()


# ---------------------------------------------------------------------------
# ── STEP 19: SAMPLING CONTROLS ────────────────────────────────────────────
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# SamplingSettings dataclass
# ---------------------------------------------------------------------------


@dataclass
class SamplingSettings:
    """Clean summary of sampling hyperparameters from ``sample_config.json``.

    Attributes:
        temperature:       Logits scaling factor — lower = more focused.
        top_k:             Keep only the top-K logits (``None`` = disabled).
        top_p:             Nucleus probability threshold (1.0 = disabled).
        repetition_penalty: Penalty for repeated generated tokens (1.0 = off).
        max_new_tokens:    Maximum tokens to generate.
        stop_on_eos:       Stop when EOS is generated.
        eos_token:         EOS token string.
        random_seed:       Seed for ``torch.manual_seed``.
        strategy:          ``"sampling"`` or ``"greedy"``.
    """

    temperature: float
    top_k: int | None
    top_p: float
    repetition_penalty: float
    max_new_tokens: int
    stop_on_eos: bool
    eos_token: str
    random_seed: int
    strategy: str


# ---------------------------------------------------------------------------
# Sampling settings extractor
# ---------------------------------------------------------------------------


def get_sampling_settings(sample_config: dict[str, Any]) -> SamplingSettings:
    """Extract and defensively validate sampling settings from sample config.

    Assumes :func:`validate_sample_config` has already been called.

    Args:
        sample_config: Loaded sample config dictionary.

    Returns:
        SamplingSettings: Validated sampling hyperparameters.

    Raises:
        ValidationError: If any value is out of range.
    """
    temperature = float(sample_config.get("temperature", 0.8))
    if temperature <= 0:
        raise ValidationError(
            f"Invalid sample_config.temperature: must be > 0, got {temperature}."
        )

    top_k_raw = sample_config.get("top_k")
    top_k: int | None = None
    if top_k_raw is not None:
        top_k = int(top_k_raw)
        if top_k <= 0:
            raise ValidationError(
                f"Invalid sample_config.top_k: must be positive int or null, got {top_k}."
            )

    top_p = float(sample_config.get("top_p", 0.9))
    if not (0 < top_p <= 1.0):
        raise ValidationError(
            f"Invalid sample_config.top_p: must be in (0, 1], got {top_p}."
        )

    rep_penalty = float(sample_config.get("repetition_penalty", 1.0))
    if rep_penalty <= 0:
        raise ValidationError(
            f"Invalid sample_config.repetition_penalty: must be > 0, got {rep_penalty}."
        )

    max_new = int(sample_config.get("max_new_tokens", 120))
    if max_new <= 0:
        raise ValidationError(
            f"Invalid sample_config.max_new_tokens: must be > 0, got {max_new}."
        )

    seed = int(sample_config.get("random_seed", 1337))
    if seed < 0:
        raise ValidationError(
            f"Invalid sample_config.random_seed: must be >= 0, got {seed}."
        )

    return SamplingSettings(
        temperature       = temperature,
        top_k             = top_k,
        top_p             = top_p,
        repetition_penalty = rep_penalty,
        max_new_tokens    = max_new,
        stop_on_eos       = bool(sample_config.get("stop_on_eos", True)),
        eos_token         = str(sample_config.get("eos_token", "<eos>")),
        random_seed       = seed,
        strategy          = "sampling",
    )


# ---------------------------------------------------------------------------
# Generation seed setter
# ---------------------------------------------------------------------------


def set_generation_seed(seed: int) -> None:
    """Set the PyTorch random seed for repeatable generation.

    Args:
        seed: Non-negative integer seed.

    Raises:
        ValidationError: If PyTorch is unavailable or seed is invalid.
    """
    ensure_torch_available()

    if not isinstance(seed, int) or seed < 0:
        raise ValidationError(
            f"set_generation_seed: seed must be a non-negative int, got {seed!r}."
        )

    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


# ---------------------------------------------------------------------------
# Logits vector validator
# ---------------------------------------------------------------------------


def validate_logits_vector(logits, *, vocab_size: int, name: str = "logits") -> None:
    """Validate that a logits tensor is a safe, finite ``[1, vocab_size]`` vector.

    Args:
        logits:     Tensor expected to have shape ``[1, vocab_size]``.
        vocab_size: Expected vocabulary size.
        name:       Human-readable label for error messages.

    Raises:
        ValidationError: If shape, dtype, NaN, or Inf checks fail.
    """
    ensure_torch_available()

    if logits.ndim != 2 or logits.shape != (1, vocab_size):
        raise ValidationError(
            f"{name} expected shape [1, {vocab_size}], got {tuple(logits.shape)}."
        )
    if not logits.is_floating_point():
        raise ValidationError(
            f"{name} must be a floating-point tensor, got dtype {logits.dtype}."
        )
    if torch.isnan(logits).any():
        raise ValidationError(f"{name} contains NaN values.")
    if torch.isinf(logits).any() and not (logits == float("-inf")).any():
        # Pure -inf is allowed (filtered tokens), but +Inf is not
        if (logits == float("inf")).any():
            raise ValidationError(f"{name} contains positive Inf values.")


# ---------------------------------------------------------------------------
# Temperature scaling
# ---------------------------------------------------------------------------


def apply_temperature(logits, temperature: float):
    """Divide logits by temperature to sharpen or flatten the distribution.

    Lower temperature → more peaked (focused) distribution.
    Higher temperature → flatter (more random) distribution.

    Args:
        logits:      Logits tensor of shape ``[1, vocab_size]``.
        temperature: Must be > 0.

    Returns:
        Tensor: Scaled logits (same shape, not in-place).

    Raises:
        ValidationError: If temperature <= 0.
    """
    if temperature <= 0:
        raise ValidationError(
            f"apply_temperature: temperature must be > 0, got {temperature}."
        )
    if temperature < 0.05:
        print_warning(
            f"Very low temperature ({temperature}) may behave almost greedily. "
            "Consider using values >= 0.1 for meaningful sampling diversity."
        )
    return logits / temperature


# ---------------------------------------------------------------------------
# Repetition penalty
# ---------------------------------------------------------------------------


def apply_repetition_penalty(
    logits,
    generated_token_ids: list[int],
    repetition_penalty: float,
):
    """Penalise tokens that have already appeared in the generation.

    For each unique previously generated token:
      - If its logit is positive: divide by ``repetition_penalty``.
      - If its logit is negative: multiply by ``repetition_penalty``.

    Args:
        logits:               Logits tensor of shape ``[1, vocab_size]``.
        generated_token_ids:  Token IDs generated so far (NOT including prompt).
        repetition_penalty:   Must be > 0.  1.0 = disabled.

    Returns:
        Tensor: Adjusted logits (cloned, not in-place).

    Raises:
        ValidationError: If repetition_penalty <= 0.
    """
    if repetition_penalty <= 0:
        raise ValidationError(
            f"apply_repetition_penalty: repetition_penalty must be > 0, "
            f"got {repetition_penalty}."
        )
    if repetition_penalty == 1.0 or not generated_token_ids:
        return logits

    vocab_size = logits.shape[-1]
    adjusted = logits.clone()

    for token_id in set(generated_token_ids):
        if not isinstance(token_id, int) or not (0 <= token_id < vocab_size):
            continue  # ignore invalid IDs silently
        value = adjusted[0, token_id]
        if value > 0:
            adjusted[0, token_id] = value / repetition_penalty
        else:
            adjusted[0, token_id] = value * repetition_penalty

    return adjusted


# ---------------------------------------------------------------------------
# Top-k filter
# ---------------------------------------------------------------------------


def filter_top_k(logits, top_k: int | None):
    """Keep only the top-K logits; set all others to -inf.

    Args:
        logits: Logits tensor of shape ``[1, vocab_size]``.
        top_k:  Number of candidates to keep.  ``None`` = disabled.

    Returns:
        Tensor: Filtered logits (cloned if modified).
    """
    if top_k is None:
        return logits

    vocab_size = logits.shape[-1]

    if top_k <= 0:
        raise ValidationError(
            f"filter_top_k: top_k must be positive, got {top_k}."
        )
    if top_k >= vocab_size:
        return logits  # nothing to filter

    values, _ = torch.topk(logits, k=top_k, dim=-1)
    threshold = values[:, -1].unsqueeze(-1)       # [1, 1]
    filtered = logits.clone()
    filtered[filtered < threshold] = float("-inf")
    return filtered


# ---------------------------------------------------------------------------
# Top-p (nucleus) filter
# ---------------------------------------------------------------------------


def filter_top_p(logits, top_p: float):
    """Keep the smallest group of tokens whose cumulative probability reaches p.

    Tokens outside the nucleus are set to -inf.

    Args:
        logits: Logits tensor of shape ``[1, vocab_size]``.
        top_p:  Cumulative probability threshold.  1.0 = disabled.

    Returns:
        Tensor: Filtered logits (not in-place).

    Raises:
        ValidationError: If top_p is out of (0, 1].
    """
    if not (0 < top_p <= 1.0):
        raise ValidationError(
            f"filter_top_p: top_p must be in (0, 1], got {top_p}."
        )
    if top_p >= 1.0:
        return logits

    # Sort logits descending and get sorted indices
    sorted_logits, sorted_indices = torch.sort(logits, descending=True, dim=-1)

    # Probabilities over sorted logits
    sorted_probs = torch.softmax(sorted_logits, dim=-1)
    cumulative_probs = torch.cumsum(sorted_probs, dim=-1)

    # Mark tokens to remove: those beyond the cumulative top_p threshold
    sorted_indices_to_remove = cumulative_probs > top_p
    # Shift right by one so the token that pushes us over top_p is kept
    sorted_indices_to_remove[..., 1:] = sorted_indices_to_remove[..., :-1].clone()
    sorted_indices_to_remove[..., 0] = False   # always keep the top token

    filtered_sorted_logits = sorted_logits.masked_fill(
        sorted_indices_to_remove, float("-inf")
    )

    # Scatter back to original token positions
    filtered_logits = torch.full_like(logits, float("-inf"))
    filtered_logits.scatter_(dim=-1, index=sorted_indices, src=filtered_sorted_logits)

    return filtered_logits


# ---------------------------------------------------------------------------
# Filtered logits safety check
# ---------------------------------------------------------------------------


def validate_filtered_logits(logits, *, vocab_size: int) -> None:
    """Confirm that at least one candidate token remains after filtering.

    Args:
        logits:     Filtered logits tensor of shape ``[1, vocab_size]``.
        vocab_size: Expected vocabulary size.

    Raises:
        ValidationError: If all logits are -inf, shape is wrong, or NaN exists.
    """
    if logits.shape != (1, vocab_size):
        raise ValidationError(
            f"validate_filtered_logits: expected shape [1, {vocab_size}], "
            f"got {tuple(logits.shape)}."
        )
    if torch.isnan(logits).any():
        raise ValidationError(
            "validate_filtered_logits: logits contain NaN after filtering. "
            "Check sampling settings."
        )
    # Check that at least one logit is not -inf
    if not (logits > float("-inf")).any():
        raise ValidationError(
            "All candidate logits were filtered out (all -inf). "
            "Increase top_k, increase top_p, or set top_k=null and top_p=1.0 "
            "to disable aggressive filtering."
        )


# ---------------------------------------------------------------------------
# Main sampling function
# ---------------------------------------------------------------------------


def sample_next_token(
    last_token_logits,
    *,
    settings: SamplingSettings,
    generated_token_ids: list[int],
    vocab_size: int,
) -> int:
    """Sample the next token ID using temperature, top-k, top-p, and rep penalty.

    Pipeline:
      raw logits → rep penalty → temperature → top-k → top-p → softmax → multinomial

    Args:
        last_token_logits:   Logits of shape ``[1, vocab_size]``.
        settings:            :class:`SamplingSettings` from config.
        generated_token_ids: Tokens generated so far (for rep penalty).
        vocab_size:          Expected vocabulary size.

    Returns:
        int: Sampled token ID.

    Raises:
        ValidationError: On invalid logits, bad settings, or empty distribution.
    """
    ensure_torch_available()

    validate_logits_vector(last_token_logits, vocab_size=vocab_size)

    filtered = last_token_logits.clone()

    # 1. Repetition penalty
    filtered = apply_repetition_penalty(
        filtered, generated_token_ids, settings.repetition_penalty
    )

    # 2. Temperature
    filtered = apply_temperature(filtered, settings.temperature)

    # 3. Top-k
    filtered = filter_top_k(filtered, settings.top_k)

    # 4. Top-p
    filtered = filter_top_p(filtered, settings.top_p)

    # 5. Safety: ensure at least one candidate remains
    validate_filtered_logits(filtered, vocab_size=vocab_size)

    # 6. Softmax → probabilities
    probs = torch.softmax(filtered, dim=-1)

    if torch.isnan(probs).any():
        raise ValidationError("Sampling probabilities contain NaN after softmax.")
    if not (probs > 0).any():
        raise ValidationError(
            "All sampling probabilities are zero. "
            "Lower temperature or adjust top-k/top-p settings."
        )

    # 7. Multinomial sample
    next_token = torch.multinomial(probs, num_samples=1)
    return int(next_token.item())


# ---------------------------------------------------------------------------
# Strategy dispatcher
# ---------------------------------------------------------------------------


def select_next_token_with_strategy(
    last_token_logits,
    *,
    settings: SamplingSettings,
    generated_token_ids: list[int],
    vocab_size: int,
) -> int:
    """Select the next token using the configured sampling strategy.

    Dispatches to :func:`sample_next_token` for sampling mode.

    Args:
        last_token_logits:   Logits tensor ``[1, vocab_size]``.
        settings:            :class:`SamplingSettings`.
        generated_token_ids: Tokens generated so far.
        vocab_size:          Expected vocabulary size.

    Returns:
        int: Selected token ID.

    Raises:
        ValidationError: If sampling fails.
    """
    return sample_next_token(
        last_token_logits,
        settings            = settings,
        generated_token_ids = generated_token_ids,
        vocab_size          = vocab_size,
    )


# ---------------------------------------------------------------------------
# Sampled generation loop
# ---------------------------------------------------------------------------


def generate_token_ids_sampled(
    *,
    model,
    tokenizer,
    config,
    sample_config: dict[str, Any],
    prompt_token_ids: list[int],
    device: str,
) -> tuple[list[int], str, SamplingSettings]:
    """Generate new token IDs using temperature, top-k, top-p, and rep penalty.

    Replaces greedy generation as the default loop from Step 19 onward.

    Args:
        model:            ``LocalForgeSLM`` in eval mode.
        tokenizer:        Loaded tokenizer.
        config:           ``LocalForgeConfig``.
        sample_config:    Sample config dictionary.
        prompt_token_ids: Token IDs of the encoded prompt.
        device:           Resolved device string.

    Returns:
        tuple: ``(generated_token_ids, stop_reason, settings)``

    Raises:
        ValidationError:  On logits or config issues.
        ModelShapeError:  If context exceeds block_size with crop disabled.
    """
    ensure_torch_available()

    if not prompt_token_ids:
        raise ValidationError("prompt_token_ids must not be empty.")

    settings = get_sampling_settings(sample_config)
    set_generation_seed(settings.random_seed)

    eos_id = get_token_id_from_token(tokenizer, settings.eos_token)
    context_window_crop = bool(sample_config.get("context_window_crop", True))
    use_amp             = bool(sample_config.get("use_amp_for_inference", False))

    all_token_ids: list[int]       = list(prompt_token_ids)
    generated_token_ids: list[int] = []

    model.eval()

    for _step in range(settings.max_new_tokens):
        idx = torch.tensor([all_token_ids], dtype=torch.long, device=device)

        if context_window_crop:
            idx = crop_context_for_generation(idx, config.block_size)
        elif idx.shape[1] > config.block_size:
            raise ModelShapeError(
                f"Context length {idx.shape[1]} exceeds block_size "
                f"{config.block_size}. Enable context_window_crop in "
                "config/sample_config.json."
            )

        with torch.no_grad():
            with get_inference_amp_context(device, use_amp):
                logits, loss = model(idx, targets=None)

        if loss is not None:
            raise ValidationError(
                "Expected loss=None during generation (no targets provided)."
            )
        if logits.ndim != 3:
            raise ValidationError(
                f"Expected 3D logits during generation, got ndim={logits.ndim}."
            )

        last_token_logits = logits[:, -1, :]   # [1, vocab_size]

        next_token_id = select_next_token_with_strategy(
            last_token_logits,
            settings            = settings,
            generated_token_ids = generated_token_ids,
            vocab_size          = config.vocab_size,
        )

        if not (0 <= next_token_id < config.vocab_size):
            raise ValidationError(
                f"Generated token ID {next_token_id} is out of range "
                f"[0, {config.vocab_size})."
            )

        generated_token_ids.append(next_token_id)
        all_token_ids.append(next_token_id)

        if settings.stop_on_eos and eos_id is not None and next_token_id == eos_id:
            return generated_token_ids, "eos_token", settings

    if not generated_token_ids:
        return generated_token_ids, "empty_generation", settings

    return generated_token_ids, "max_new_tokens", settings


# ---------------------------------------------------------------------------
# Sampling settings table printer
# ---------------------------------------------------------------------------


def print_sampling_settings_table(settings: SamplingSettings) -> None:
    """Print a Rich table summarising the active sampling configuration.

    Args:
        settings: Populated :class:`SamplingSettings`.
    """
    print_config_table(
        "Sampling Settings",
        {
            "strategy":          settings.strategy,
            "temperature":       settings.temperature,
            "top_k":             settings.top_k if settings.top_k is not None else "disabled",
            "top_p":             settings.top_p,
            "repetition_penalty": settings.repetition_penalty,
            "max_new_tokens":    settings.max_new_tokens,
            "stop_on_eos":       settings.stop_on_eos,
            "eos_token":         settings.eos_token,
            "random_seed":       settings.random_seed,
        },
    )


# ---------------------------------------------------------------------------
# Sampled generation entry point
# ---------------------------------------------------------------------------


def run_sampled_generation() -> dict[str, Any]:
    """Run one full sampled generation pass with optional streaming output.

    Steps:
      1. Build generation context.
      2. Validate streaming settings.
      3. Encode prompt.
      4. Print sampling settings and generation header.
      5. Generate via streaming-capable sampling loop.
      6. Decode and print results.

    Returns:
        dict: JSON-friendly generation result summary.
    """
    safe_print_step("inference", "🎛️ Sampled Text Generation")

    context = build_generation_context()
    validate_streaming_settings(context.sample_config)

    prompt         = str(context.sample_config["prompt"])
    tok_path       = resolve_project_path(
        str(context.sample_config["tokenizer_path"])
    )

    prompt_token_ids   = encode_prompt_for_inference(prompt, tok_path, add_bos=False)
    prompt_token_count = len(prompt_token_ids)

    settings      = get_sampling_settings(context.sample_config)
    stream_output = bool(context.sample_config.get("stream_output", False))
    delay_seconds = float(context.sample_config.get("typewriter_delay_seconds", 0.0))

    print_sampling_settings_table(settings)
    print_generation_header(prompt, settings, streaming=stream_output)

    callback = make_stream_callback(
        tokenizer     = context.tokenizer,
        enabled       = stream_output,
        delay_seconds = delay_seconds,
    )

    if stream_output:
        sys.stdout.write("\nGenerated Text:\n")
        sys.stdout.flush()

    generated_ids, stop_reason, used_settings = generate_token_ids_sampled_streaming(
        model            = context.model,
        tokenizer        = context.tokenizer,
        config           = context.config,
        sample_config    = context.sample_config,
        prompt_token_ids = prompt_token_ids,
        device           = context.device,
        on_token         = callback,
    )

    if stream_output:
        sys.stdout.write("\n")
        sys.stdout.flush()

    generated_token_count = len(generated_ids)
    generated_text = decode_token_ids_safe(generated_ids, tokenizer=context.tokenizer)
    full_text      = decode_token_ids_safe(
        prompt_token_ids + generated_ids, tokenizer=context.tokenizer
    )

    result = GenerationResult(
        prompt                    = prompt,
        generated_text            = generated_text,
        full_text                 = full_text,
        prompt_token_count        = prompt_token_count,
        generated_token_count     = generated_token_count,
        total_token_count         = prompt_token_count + generated_token_count,
        max_new_tokens            = used_settings.max_new_tokens,
        stop_reason               = stop_reason,
        device                    = context.device,
        checkpoint_path           = context.checkpoint_path,
        checkpoint_format         = context.checkpoint_format,
        temperature               = used_settings.temperature,
        top_k                     = used_settings.top_k,
        top_p                     = used_settings.top_p,
        repetition_penalty        = used_settings.repetition_penalty,
        sampling_strategy         = used_settings.strategy,
        random_seed               = used_settings.random_seed,
        stream_output             = stream_output,
        typewriter_delay_seconds  = delay_seconds,
    )

    # Generation summary table
    print_config_table(
        "Generation Summary",
        {
            "device":                 result.device,
            "checkpoint_path":        result.checkpoint_path,
            "checkpoint_format":      result.checkpoint_format,
            "prompt_token_count":     result.prompt_token_count,
            "generated_token_count":  result.generated_token_count,
            "total_token_count":      result.total_token_count,
            "stop_reason":            result.stop_reason,
            "sampling_strategy":      result.sampling_strategy,
            "stream_output":          result.stream_output,
            "typewriter_delay":       result.typewriter_delay_seconds,
        },
    )

    # Only print full text panel if we did not already stream it
    if not stream_output:
        print_info(f"[bold]Generated Text[/bold]\n\n{result.full_text}")

    if generated_token_count == 0:
        print_warning(
            "No tokens were generated. The model may have produced EOS immediately, "
            "or max_new_tokens is too small. "
            "Try a different prompt or increase max_new_tokens in sample_config.json."
        )
    else:
        print_success(
            f"Sampled text generation completed. "
            f"Generated {generated_token_count} token(s), "
            f"stop reason: {stop_reason}."
        )

    print_warning(
        "Chat memory, conversation history, and prompt templates "
        "are not implemented in Step 20."
    )

    return {
        "prompt":                    result.prompt,
        "generated_text":            result.generated_text,
        "full_text":                 result.full_text,
        "prompt_token_count":        result.prompt_token_count,
        "generated_token_count":     result.generated_token_count,
        "total_token_count":         result.total_token_count,
        "max_new_tokens":            result.max_new_tokens,
        "stop_reason":               result.stop_reason,
        "device":                    result.device,
        "checkpoint_path":           result.checkpoint_path,
        "checkpoint_format":         result.checkpoint_format,
        "temperature":               result.temperature,
        "top_k":                     result.top_k,
        "top_p":                     result.top_p,
        "repetition_penalty":        result.repetition_penalty,
        "sampling_strategy":         result.sampling_strategy,
        "random_seed":               result.random_seed,
        "stream_output":             result.stream_output,
        "typewriter_delay_seconds":  result.typewriter_delay_seconds,
    }


# ---------------------------------------------------------------------------
# ── STEP 20: STREAMING OUTPUT AND INTERACTIVE PROMPT MODE ─────────────────
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# New dataclasses
# ---------------------------------------------------------------------------


@dataclass
class StreamingGenerationEvent:
    """Represents one generated token event for streaming output.

    Do not store logits, probabilities, model, or tokenizer here.

    Attributes:
        token_id:              Generated token ID.
        token_index:           Zero-based index in the generation sequence.
        token_text:            Decoded text for this token.
        total_generated_tokens: Running total of tokens generated so far.
        stop_reason:           Set when generation stops, ``None`` otherwise.
    """

    token_id: int
    token_index: int
    token_text: str
    total_generated_tokens: int
    stop_reason: str | None = None


@dataclass
class InteractiveSessionResult:
    """Summary returned when interactive prompt mode ends.

    Attributes:
        prompts_handled:    Number of prompts successfully processed.
        exit_reason:        Why the session ended:
                            ``"user_exit_command"``, ``"keyboard_interrupt"``,
                            ``"empty_input_limit"``, or ``"error"``.
        device:             Resolved device string.
        checkpoint_path:    Relative path to the loaded checkpoint.
        checkpoint_format:  ``"pt"`` or ``"safetensors"``.
    """

    prompts_handled: int
    exit_reason: str
    device: str
    checkpoint_path: str
    checkpoint_format: str


# ---------------------------------------------------------------------------
# Streaming settings validator
# ---------------------------------------------------------------------------


def validate_streaming_settings(sample_config: dict[str, Any]) -> None:
    """Validate streaming and interactive mode fields in sample config.

    Args:
        sample_config: Loaded sample config dictionary.

    Raises:
        ValidationError: If any streaming field is missing or invalid.
    """
    so = sample_config.get("stream_output")
    if not isinstance(so, bool):
        raise ValidationError(
            f"Invalid sample_config.stream_output: expected bool, got {so!r}."
        )

    tds = sample_config.get("typewriter_delay_seconds")
    if tds is None or not isinstance(tds, (int, float)) or float(tds) < 0:
        raise ValidationError(
            f"Invalid sample_config.typewriter_delay_seconds: "
            f"expected value >= 0, got {tds!r}."
        )

    im = sample_config.get("interactive_mode")
    if not isinstance(im, bool):
        raise ValidationError(
            f"Invalid sample_config.interactive_mode: expected bool, got {im!r}."
        )


# ---------------------------------------------------------------------------
# Low-level streaming writer
# ---------------------------------------------------------------------------


def write_stream_text(text: str, *, delay_seconds: float = 0.0) -> None:
    """Write text to stdout without a trailing newline, then flush.

    Args:
        text:          Text chunk to write (may be empty; no-op if so).
        delay_seconds: Optional delay after writing (typewriter effect).
    """
    if not text:
        return
    sys.stdout.write(text)
    sys.stdout.flush()
    if delay_seconds > 0:
        time.sleep(delay_seconds)


# ---------------------------------------------------------------------------
# Single token decoder
# ---------------------------------------------------------------------------


def decode_single_token_safe(token_id: int, tokenizer=None) -> str:
    """Decode a single token ID into its text representation.

    Args:
        token_id:  Integer token ID.
        tokenizer: Optional pre-loaded tokenizer.

    Returns:
        str: Decoded text.  Empty string on failure (with a warning).
    """
    if not isinstance(token_id, int):
        return ""
    try:
        return decode_token_ids_safe([token_id], tokenizer=tokenizer)
    except Exception as exc:  # noqa: BLE001
        print_warning(
            f"Could not decode token ID {token_id}: {exc}. "
            "Skipping display for this token."
        )
        return ""


# ---------------------------------------------------------------------------
# Streaming flag helper
# ---------------------------------------------------------------------------


def should_stream_output(sample_config: dict[str, Any]) -> bool:
    """Return whether token-by-token streaming output is enabled.

    Args:
        sample_config: Loaded sample config dictionary.

    Returns:
        bool: ``True`` if ``stream_output`` is ``True`` in config.
    """
    validate_streaming_settings(sample_config)
    return bool(sample_config["stream_output"])


# ---------------------------------------------------------------------------
# Stream callback factory
# ---------------------------------------------------------------------------


def make_stream_callback(
    *,
    tokenizer,
    enabled: bool,
    delay_seconds: float,
) -> Callable[[StreamingGenerationEvent], None]:
    """Return a callback that prints each generated token as it is produced.

    Args:
        tokenizer:      Loaded tokenizer (used to decode token text if absent).
        enabled:        If ``False``, returns a no-op callback.
        delay_seconds:  Typewriter delay after each token.

    Returns:
        Callable: Callback accepting a :class:`StreamingGenerationEvent`.
    """
    if not enabled:
        def _noop(event: StreamingGenerationEvent) -> None:
            pass
        return _noop

    def _stream(event: StreamingGenerationEvent) -> None:
        text = event.token_text
        if not text:
            text = decode_single_token_safe(event.token_id, tokenizer=tokenizer)
        write_stream_text(text, delay_seconds=delay_seconds)

    return _stream


# ---------------------------------------------------------------------------
# Streaming generation loop (core engine from Step 20 onward)
# ---------------------------------------------------------------------------


def generate_token_ids_sampled_streaming(
    *,
    model,
    tokenizer,
    config,
    sample_config: dict[str, Any],
    prompt_token_ids: list[int],
    device: str,
    on_token: Callable[[StreamingGenerationEvent], None] | None = None,
) -> tuple[list[int], str, SamplingSettings]:
    """Generate token IDs using sampling controls with optional streaming callback.

    This is the shared engine for both one-shot and interactive generation.
    Each generated token is passed to ``on_token`` (if provided) immediately
    after selection, enabling real-time streaming output.

    Args:
        model:            ``LocalForgeSLM`` in eval mode.
        tokenizer:        Loaded tokenizer.
        config:           ``LocalForgeConfig``.
        sample_config:    Sample config dictionary.
        prompt_token_ids: Token IDs of the encoded prompt.
        device:           Resolved device string.
        on_token:         Optional callback invoked per generated token.

    Returns:
        tuple: ``(generated_token_ids, stop_reason, settings)``

    Raises:
        ValidationError:  On logits or config issues.
        ModelShapeError:  If context exceeds block_size with crop disabled.
    """
    ensure_torch_available()

    if not prompt_token_ids:
        raise ValidationError("prompt_token_ids must not be empty.")

    settings            = get_sampling_settings(sample_config)
    set_generation_seed(settings.random_seed)

    eos_id              = get_token_id_from_token(tokenizer, settings.eos_token)
    context_window_crop = bool(sample_config.get("context_window_crop", True))
    use_amp             = bool(sample_config.get("use_amp_for_inference", False))

    all_token_ids: list[int]       = list(prompt_token_ids)
    generated_token_ids: list[int] = []

    model.eval()

    for step_idx in range(settings.max_new_tokens):
        idx = torch.tensor([all_token_ids], dtype=torch.long, device=device)

        if context_window_crop:
            idx = crop_context_for_generation(idx, config.block_size)
        elif idx.shape[1] > config.block_size:
            raise ModelShapeError(
                f"Context length {idx.shape[1]} exceeds block_size "
                f"{config.block_size}. Enable context_window_crop in "
                "config/sample_config.json."
            )

        with torch.no_grad():
            with get_inference_amp_context(device, use_amp):
                logits, loss = model(idx, targets=None)

        if loss is not None:
            raise ValidationError(
                "Expected loss=None during generation (no targets provided)."
            )
        if logits.ndim != 3:
            raise ValidationError(
                f"Expected 3D logits during generation, got ndim={logits.ndim}."
            )

        last_token_logits = logits[:, -1, :]

        next_token_id = select_next_token_with_strategy(
            last_token_logits,
            settings            = settings,
            generated_token_ids = generated_token_ids,
            vocab_size          = config.vocab_size,
        )

        if not (0 <= next_token_id < config.vocab_size):
            raise ValidationError(
                f"Generated token ID {next_token_id} is out of range "
                f"[0, {config.vocab_size})."
            )

        generated_token_ids.append(next_token_id)
        all_token_ids.append(next_token_id)

        # Streaming callback
        if on_token is not None:
            token_text = decode_single_token_safe(next_token_id, tokenizer=tokenizer)
            event = StreamingGenerationEvent(
                token_id               = next_token_id,
                token_index            = step_idx,
                token_text             = token_text,
                total_generated_tokens = len(generated_token_ids),
                stop_reason            = None,
            )
            on_token(event)

        if settings.stop_on_eos and eos_id is not None and next_token_id == eos_id:
            return generated_token_ids, "eos_token", settings

    if not generated_token_ids:
        return generated_token_ids, "empty_generation", settings

    return generated_token_ids, "max_new_tokens", settings


# ---------------------------------------------------------------------------
# Generation header printer
# ---------------------------------------------------------------------------


def print_generation_header(
    prompt: str,
    settings: SamplingSettings,
    *,
    streaming: bool,
) -> None:
    """Print a concise pre-generation summary.

    Args:
        prompt:    The user's prompt string.
        settings:  Active :class:`SamplingSettings`.
        streaming: Whether streaming output is enabled.
    """
    preview = prompt.replace("\n", " ")[:120]
    if len(prompt) > 120:
        preview += "…"

    print_config_table(
        "Generating",
        {
            "prompt_preview":   preview,
            "max_new_tokens":   settings.max_new_tokens,
            "temperature":      settings.temperature,
            "top_k":            settings.top_k if settings.top_k is not None else "disabled",
            "top_p":            settings.top_p,
            "repetition_penalty": settings.repetition_penalty,
            "streaming":        streaming,
        },
    )


# ---------------------------------------------------------------------------
# Interactive mode helpers
# ---------------------------------------------------------------------------


def print_interactive_help() -> None:
    """Print the list of interactive session commands."""
    print_info(
        "Interactive Commands\n\n"
        "  /help   Show this help message\n"
        "  /clear  Clear visual spacing in the terminal\n"
        "  /exit   Exit interactive mode\n"
        "  /quit   Exit interactive mode\n\n"
        "Each prompt is standalone — no chat memory or conversation history."
    )


def handle_interactive_command(command: str) -> str:
    """Classify an interactive input as a command or regular prompt.

    Args:
        command: Raw user input string.

    Returns:
        str: ``"help"``, ``"clear"``, ``"exit"``, or ``"none"``.
    """
    normalized = command.strip().lower()
    if normalized == "/help":
        return "help"
    if normalized == "/clear":
        return "clear"
    if normalized in ("/exit", "/quit"):
        return "exit"
    return "none"


# ---------------------------------------------------------------------------
# Single-prompt generation (reuses loaded context)
# ---------------------------------------------------------------------------


def generate_for_prompt(
    *,
    context: GenerationContext,
    prompt: str,
    stream_output: bool,
) -> GenerationResult:
    """Generate text for one prompt using an already-loaded ``GenerationContext``.

    The context (model, tokenizer, config) is reused as-is.  No history is
    injected.  Each call is fully standalone.

    Args:
        context:       Populated :class:`GenerationContext`.
        prompt:        Non-empty prompt string.
        stream_output: Whether to stream token output to stdout.

    Returns:
        GenerationResult: Summary of the generation.

    Raises:
        ValidationError:  If prompt is empty or logits are bad.
        ModelShapeError:  On context window issues.
    """
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValidationError("Prompt must be a non-empty string.")

    tok_path = resolve_project_path(
        str(context.sample_config["tokenizer_path"])
    )
    prompt_token_ids   = encode_prompt_for_inference(prompt, tok_path, add_bos=False)
    prompt_token_count = len(prompt_token_ids)

    settings      = get_sampling_settings(context.sample_config)
    delay_seconds = float(context.sample_config.get("typewriter_delay_seconds", 0.0))

    callback = make_stream_callback(
        tokenizer     = context.tokenizer,
        enabled       = stream_output,
        delay_seconds = delay_seconds,
    )

    if stream_output:
        sys.stdout.write("\nGenerated Text:\n")
        sys.stdout.flush()

    generated_ids, stop_reason, used_settings = generate_token_ids_sampled_streaming(
        model            = context.model,
        tokenizer        = context.tokenizer,
        config           = context.config,
        sample_config    = context.sample_config,
        prompt_token_ids = prompt_token_ids,
        device           = context.device,
        on_token         = callback,
    )

    if stream_output:
        sys.stdout.write("\n")
        sys.stdout.flush()

    generated_token_count = len(generated_ids)
    generated_text = decode_token_ids_safe(generated_ids, tokenizer=context.tokenizer)
    full_text      = decode_token_ids_safe(
        prompt_token_ids + generated_ids, tokenizer=context.tokenizer
    )

    return GenerationResult(
        prompt                    = prompt,
        generated_text            = generated_text,
        full_text                 = full_text,
        prompt_token_count        = prompt_token_count,
        generated_token_count     = generated_token_count,
        total_token_count         = prompt_token_count + generated_token_count,
        max_new_tokens            = used_settings.max_new_tokens,
        stop_reason               = stop_reason,
        device                    = context.device,
        checkpoint_path           = context.checkpoint_path,
        checkpoint_format         = context.checkpoint_format,
        temperature               = used_settings.temperature,
        top_k                     = used_settings.top_k,
        top_p                     = used_settings.top_p,
        repetition_penalty        = used_settings.repetition_penalty,
        sampling_strategy         = used_settings.strategy,
        random_seed               = used_settings.random_seed,
        stream_output             = stream_output,
        typewriter_delay_seconds  = delay_seconds,
    )


# ---------------------------------------------------------------------------
# Interactive prompt mode
# ---------------------------------------------------------------------------


def run_interactive_prompt_mode() -> dict[str, Any]:
    """Start a local interactive prompt loop.

    Each prompt is treated as a fresh standalone generation — no history,
    no memory, no previous context injection.

    Supports:
      ``/help``  — print command list
      ``/clear`` — add visual spacing
      ``/exit``  — exit the session
      ``/quit``  — exit the session
      Ctrl+C     — clean exit

    Returns:
        dict: Session summary with prompts handled and exit reason.
    """
    safe_print_step("inference", "💬 Interactive Prompt Mode")

    context = build_generation_context()

    validate_streaming_settings(context.sample_config)

    settings      = get_sampling_settings(context.sample_config)
    stream_output = bool(context.sample_config.get("stream_output", False))

    print_sampling_settings_table(settings)
    print_interactive_help()

    print_warning(
        "Interactive mode does not use chat memory or conversation history. "
        "Each prompt is standalone."
    )

    prompts_handled = 0
    empty_inputs    = 0
    max_empty       = 3

    try:
        while True:
            try:
                user_prompt = input("\nForgeMind prompt> ").strip()
            except EOFError:
                print_warning(
                    "\nInput stream closed (EOF). "
                    "Exiting interactive mode cleanly."
                )
                return {
                    "prompts_handled":  prompts_handled,
                    "exit_reason":      "input_stream_closed",
                    "device":           context.device,
                    "checkpoint_path":  context.checkpoint_path,
                    "checkpoint_format": context.checkpoint_format,
                }

            if not user_prompt:
                empty_inputs += 1
                print_warning(f"Empty prompt ignored. ({empty_inputs}/{max_empty})")
                if empty_inputs >= max_empty:
                    print_info("Too many empty prompts. Exiting interactive mode.")
                    return {
                        "prompts_handled":  prompts_handled,
                        "exit_reason":      "empty_input_limit",
                        "device":           context.device,
                        "checkpoint_path":  context.checkpoint_path,
                        "checkpoint_format": context.checkpoint_format,
                    }
                continue

            empty_inputs = 0  # reset on non-empty input

            cmd = handle_interactive_command(user_prompt)

            if cmd == "help":
                print_interactive_help()
                continue

            if cmd == "clear":
                sys.stdout.write("\n" * 4)
                sys.stdout.flush()
                continue

            if cmd == "exit":
                print_success("Interactive prompt mode closed.")
                return {
                    "prompts_handled":  prompts_handled,
                    "exit_reason":      "user_exit_command",
                    "device":           context.device,
                    "checkpoint_path":  context.checkpoint_path,
                    "checkpoint_format": context.checkpoint_format,
                }

            # Regular prompt — generate
            try:
                result = generate_for_prompt(
                    context       = context,
                    prompt        = user_prompt,
                    stream_output = stream_output,
                )
                prompts_handled += 1

                if not stream_output:
                    print_info(f"[bold]Generated Text[/bold]\n\n{result.full_text}")

                print_info(
                    f"  tokens: {result.generated_token_count}  "
                    f"stop: {result.stop_reason}"
                )

            except (ValidationError, ModelShapeError) as exc:
                from src.errors import format_exception_message
                print_error(
                    format_exception_message(exc),
                    tip="Try a different prompt or check config/sample_config.json.",
                )
                # Keep session running after per-prompt errors
                continue

    except KeyboardInterrupt:
        print_warning(
            "\nInteractive prompt mode interrupted by user (Ctrl+C)."
        )
        return {
            "prompts_handled":  prompts_handled,
            "exit_reason":      "keyboard_interrupt",
            "device":           context.device,
            "checkpoint_path":  context.checkpoint_path,
            "checkpoint_format": context.checkpoint_format,
        }

    return {
        "prompts_handled":  prompts_handled,
        "exit_reason":      "user_exit_command",
        "device":           context.device,
        "checkpoint_path":  context.checkpoint_path,
        "checkpoint_format": context.checkpoint_format,
    }


# ---------------------------------------------------------------------------
# Config-driven mode dispatcher
# ---------------------------------------------------------------------------


def run_sample_mode_from_config() -> dict[str, Any]:
    """Run generation in the mode configured by ``sample_config.interactive_mode``.

    - ``interactive_mode: true``  → :func:`run_interactive_prompt_mode`
    - ``interactive_mode: false`` → :func:`run_sampled_generation`

    This is the correct target for ``python main.py --mode sample``.

    Returns:
        dict: Result from whichever mode was selected.
    """
    sample_config = load_sample_config()
    validate_sample_config(sample_config)
    validate_streaming_settings(sample_config)

    if bool(sample_config.get("interactive_mode", False)):
        return run_interactive_prompt_mode()
    else:
        return run_sampled_generation()


# ---------------------------------------------------------------------------
# Module entry point  (Step 20 — full argparse)


def main() -> int:
    """Entry point for  python -m src.inference.

    Supports:
        python -m src.inference                  run mode from sample_config
        python -m src.inference --check          run setup check only
        python -m src.inference --generate       run one-shot sampled generation
        python -m src.inference --interactive    start interactive prompt mode
        python -m src.inference --sample-mode    run mode from sample_config
        python -m src.inference --greedy         run original greedy generation

    Returns:
        int: 0 on success, 1 on error.
    """
    import argparse
    from src.errors import format_exception_message

    parser = argparse.ArgumentParser(
        prog="python -m src.inference",
        description="ForgeMind Studio — NanoText-Core Inference",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="run inference setup check only (no text generation)",
    )
    parser.add_argument(
        "--generate",
        action="store_true",
        help="run one-shot sampled generation (temperature/top-k/top-p)",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="start local interactive prompt mode",
    )
    parser.add_argument(
        "--sample-mode",
        action="store_true",
        dest="sample_mode",
        help="run generation mode as configured in sample_config.json",
    )
    parser.add_argument(
        "--greedy",
        action="store_true",
        help="run original greedy argmax generation (Step 18 behaviour)",
    )
    args = parser.parse_args()

    try:
        if args.check:
            run_inference_setup_check()
        elif args.interactive:
            run_interactive_prompt_mode()
        elif args.generate:
            run_sampled_generation()
        elif args.sample_mode:
            run_sample_mode_from_config()
        elif args.greedy:
            safe_print_step("inference", "💬 Greedy Text Generation (--greedy)")
            context = build_generation_context()
            tok_path = resolve_project_path(
                str(context.sample_config["tokenizer_path"])
            )
            prompt = str(context.sample_config["prompt"])
            prompt_ids = encode_prompt_for_inference(prompt, tok_path, add_bos=False)
            generated_ids, stop_reason = generate_token_ids_greedy(
                model=context.model,
                tokenizer=context.tokenizer,
                config=context.config,
                sample_config=context.sample_config,
                prompt_token_ids=prompt_ids,
                device=context.device,
            )
            full_text = decode_token_ids_safe(
                prompt_ids + generated_ids, tokenizer=context.tokenizer
            )
            print_info(f"[bold]Generated Text (greedy)[/bold]\n\n{full_text}")
            print_success(
                f"Greedy generation completed. "
                f"Generated {len(generated_ids)} token(s), stop: {stop_reason}."
            )
        else:
            # No args: respect sample_config.interactive_mode
            run_sample_mode_from_config()
        return 0
    except (ValidationError, CheckpointError, ModelShapeError) as exc:
        print_error(
            format_exception_message(exc),
            tip="Fix the issue above and retry.",
        )
        return 1
    except KeyboardInterrupt:
        print_warning("\n[Interrupted by user]")
        return 0
    except Exception as exc:  # noqa: BLE001
        print_error(
            format_exception_message(exc),
            tip="Run with --debug for the full traceback.",
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
