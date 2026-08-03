"""
ForgeMind Studio — device.py

Safe hardware / compute-device detection for local training and inference.

This module tries to import PyTorch and inspect available backends. If
PyTorch is not installed it degrades gracefully to a CPU-only result
without raising any exceptions.

Priority order for device selection:
    1. CUDA  — NVIDIA GPU (if torch.cuda.is_available())
    2. MPS   — Apple Silicon GPU (if torch.backends.mps.is_available())
    3. CPU   — universal fallback

No tensors are created here. Device detection is pure inspection only.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass  # torch is imported at runtime to stay failure-safe


# ---------------------------------------------------------------------------
# PyTorch availability probe
# ---------------------------------------------------------------------------


def is_torch_available() -> bool:
    """Return True if PyTorch can be imported successfully.

    Returns:
        bool: True if ``import torch`` succeeds, False otherwise.
    """
    try:
        import torch  # noqa: F401
        return True
    except ImportError:
        return False


# ---------------------------------------------------------------------------
# Device name
# ---------------------------------------------------------------------------


def get_default_device_name() -> str:
    """Return the name of the best available compute device.

    Returns:
        str: One of ``"cuda"``, ``"mps"``, or ``"cpu"``.
    """
    if not is_torch_available():
        return "cpu"

    import torch

    if torch.cuda.is_available():
        return "cuda"

    # MPS backend was stabilised in PyTorch 2.x; guard for older builds
    mps_available = (
        hasattr(torch.backends, "mps")
        and torch.backends.mps.is_available()
    )
    if mps_available:
        return "mps"

    return "cpu"


# ---------------------------------------------------------------------------
# Device summary
# ---------------------------------------------------------------------------


def get_device_summary() -> dict[str, object]:
    """Return a human-readable summary of the current compute environment.

    The returned dictionary is safe to pass directly to
    ``src.console.print_config_table()``.

    Returns:
        dict: Keys: ``torch_available``, ``selected_device``,
              ``cuda_available``, ``mps_available``, ``device_note``.
    """
    torch_ok = is_torch_available()
    selected = get_default_device_name()

    cuda_available: bool = False
    mps_available: bool = False

    if torch_ok:
        import torch

        cuda_available = torch.cuda.is_available()
        mps_available = (
            hasattr(torch.backends, "mps")
            and torch.backends.mps.is_available()
        )

    # Human-friendly note
    if not torch_ok:
        note = (
            "PyTorch is not installed. "
            "Install dependencies with: pip install -r requirements.txt"
        )
    elif selected == "cuda":
        note = "CUDA GPU detected. Training will use GPU acceleration."
    elif selected == "mps":
        note = "Apple MPS detected. Training will use Apple Silicon GPU."
    else:
        note = (
            "CPU fallback active. "
            "Training will work, but it may be slow on large models."
        )

    return {
        "torch_available": torch_ok,
        "selected_device": selected,
        "cuda_available": cuda_available,
        "mps_available": mps_available,
        "device_note": note,
    }


# ---------------------------------------------------------------------------
# Pretty print helper
# ---------------------------------------------------------------------------


def print_device_summary() -> None:
    """Print the device summary as a formatted config table.

    Uses :func:`src.console.print_config_table` so the output is styled
    consistently with the rest of the application.
    """
    # Import here to avoid circular imports at module load time
    from src.console import print_config_table

    summary = get_device_summary()
    print_config_table("Compute Device", summary)
