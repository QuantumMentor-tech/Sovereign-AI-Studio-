"""
ForgeMind Studio — seed.py

Reproducibility seed helpers.

Consistent seeding across Python's ``random`` module, NumPy, and PyTorch
ensures that experiments produce the same results when run with the same
seed. This is critical for debugging and result comparison.

Each setter is independent and fail-safe:
  - If NumPy is not installed, ``set_numpy_seed`` silently skips.
  - If PyTorch is not installed, ``set_torch_seed`` silently skips.
  - ``set_global_seed`` calls all three and reports what was actually set.
"""

from __future__ import annotations

import random


# ---------------------------------------------------------------------------
# Default seed
# ---------------------------------------------------------------------------


def get_default_seed() -> int:
    """Return the default random seed used throughout ForgeMind Studio.

    Returns:
        int: 1337 — a conventional, memorable default seed value.
    """
    return 1337


# ---------------------------------------------------------------------------
# Individual setters
# ---------------------------------------------------------------------------


def set_python_seed(seed: int = 1337) -> None:
    """Seed Python's built-in ``random`` module.

    Args:
        seed: Integer seed value. Defaults to 1337.
    """
    random.seed(seed)


def set_numpy_seed(seed: int = 1337) -> None:
    """Seed NumPy's random number generator if NumPy is installed.

    Silently skips if NumPy is not available so the project does not crash
    on machines where NumPy has not been installed yet.

    Args:
        seed: Integer seed value. Defaults to 1337.
    """
    try:
        import numpy as np
        np.random.seed(seed)
    except ImportError:
        pass  # NumPy not available — skip without raising


def set_torch_seed(seed: int = 1337) -> None:
    """Seed PyTorch's CPU (and CUDA if available) random number generator.

    Silently skips if PyTorch is not installed. Does not enable
    deterministic algorithm mode — that carries a performance cost and
    will be an opt-in flag added in a later training phase.

    Args:
        seed: Integer seed value. Defaults to 1337.
    """
    try:
        import torch
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass  # PyTorch not available — skip without raising


# ---------------------------------------------------------------------------
# Global seed setter
# ---------------------------------------------------------------------------


def set_global_seed(seed: int = 1337) -> dict[str, object]:
    """Seed all available random number generators from a single value.

    Calls :func:`set_python_seed`, :func:`set_numpy_seed`, and
    :func:`set_torch_seed` in order. Each one is called unconditionally;
    missing libraries are skipped silently.

    Args:
        seed: Integer seed value. Defaults to 1337.

    Returns:
        dict: Status report with keys:
            - ``python_seed`` (int): The seed value that was applied.
            - ``numpy_seed_set`` (bool): True if NumPy was available.
            - ``torch_seed_set`` (bool): True if PyTorch was available.
    """
    set_python_seed(seed)

    numpy_ok = False
    try:
        import numpy as np  # noqa: F401
        set_numpy_seed(seed)
        numpy_ok = True
    except ImportError:
        pass

    torch_ok = False
    try:
        import torch  # noqa: F401
        set_torch_seed(seed)
        torch_ok = True
    except ImportError:
        pass

    return {
        "python_seed": seed,
        "numpy_seed_set": numpy_ok,
        "torch_seed_set": torch_ok,
    }
