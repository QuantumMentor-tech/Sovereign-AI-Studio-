"""
ForgeMind Studio — paths.py

Centralized project path constants and path utility helpers.

All other modules must import paths from this file rather than building
their own relative paths. This guarantees the project works correctly
regardless of the working directory from which it is launched, and on
Windows, macOS, and Linux without modification.

Path constants are resolved at import time. Helper functions provide
safe directory creation and existence checks.
"""

from __future__ import annotations

from pathlib import Path

from src.errors import PathError


# ---------------------------------------------------------------------------
# Root anchor
# ---------------------------------------------------------------------------

# Resolve from the location of this file: src/ -> project root
PROJECT_ROOT: Path = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# Top-level directory constants
# ---------------------------------------------------------------------------

CONFIG_DIR: Path = PROJECT_ROOT / "config"
DATA_DIR: Path = PROJECT_ROOT / "data"
DATA_INPUT_DIR: Path = DATA_DIR / "input"
DATA_PROCESSED_DIR: Path = DATA_DIR / "processed"
DATA_SHARDS_DIR: Path = DATA_DIR / "shards"
CHECKPOINT_DIR: Path = PROJECT_ROOT / "checkpoints"
LOG_DIR: Path = PROJECT_ROOT / "logs"
DOCS_DIR: Path = PROJECT_ROOT / "docs"
TESTS_DIR: Path = PROJECT_ROOT / "tests"


# ---------------------------------------------------------------------------
# Config file path constants
# ---------------------------------------------------------------------------

DATA_CONFIG_PATH: Path = CONFIG_DIR / "data_config.json"
MODEL_CONFIG_PATH: Path = CONFIG_DIR / "model_config.json"
TRAIN_CONFIG_PATH: Path = CONFIG_DIR / "train_config.json"
SAMPLE_CONFIG_PATH: Path = CONFIG_DIR / "sample_config.json"


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------


def project_path(*parts: str) -> Path:
    """Return an absolute path anchored at the project root.

    Args:
        *parts: One or more path components to join under PROJECT_ROOT.

    Returns:
        Path: Resolved absolute path under the project root.

    Example:
        >>> project_path("data", "input", "corpus.txt")
        PosixPath('/path/to/ForgeMind-Studio/data/input/corpus.txt')
    """
    return PROJECT_ROOT.joinpath(*parts)


def ensure_directory(path: Path) -> Path:
    """Create *path* as a directory (including any missing parents) if it does
    not already exist, then return it.

    Args:
        path: The directory path to create.

    Returns:
        Path: The same path that was passed in.

    Raises:
        PathError: If the path exists but is a file, or if creation fails.
    """
    try:
        path.mkdir(parents=True, exist_ok=True)
    except FileExistsError:
        raise PathError(
            f"Cannot create directory — a file already exists at: {path}"
        )
    except OSError as exc:
        raise PathError(f"Failed to create directory '{path}': {exc}") from exc
    return path


def ensure_core_directories() -> None:
    """Create all core project directories if they are missing.

    This is safe to call at startup — it will never delete existing files
    or overwrite content. Already-existing directories are silently skipped.

    Directories created (relative to project root):
        config/, data/input/, data/processed/, data/shards/,
        checkpoints/, logs/, docs/, tests/
    """
    core_dirs = [
        CONFIG_DIR,
        DATA_INPUT_DIR,
        DATA_PROCESSED_DIR,
        DATA_SHARDS_DIR,
        CHECKPOINT_DIR,
        LOG_DIR,
        DOCS_DIR,
        TESTS_DIR,
    ]
    for directory in core_dirs:
        ensure_directory(directory)


def path_exists(path: Path) -> bool:
    """Return True if *path* exists on the filesystem (file or directory).

    Args:
        path: The path to check.

    Returns:
        bool: True if the path exists, False otherwise.
    """
    return path.exists()


def get_required_config_paths() -> dict[str, Path]:
    """Return a mapping of config name to its expected absolute Path.

    Returns:
        dict[str, Path]: Keys are short names, values are Path objects.
    """
    return {
        "data_config": DATA_CONFIG_PATH,
        "model_config": MODEL_CONFIG_PATH,
        "train_config": TRAIN_CONFIG_PATH,
        "sample_config": SAMPLE_CONFIG_PATH,
    }


def check_required_config_files() -> dict[str, bool]:
    """Check whether each required config file exists.

    Returns:
        dict[str, bool]: Maps each config short name to True (exists)
        or False (missing).

    Example:
        >>> check_required_config_files()
        {'data_config': True, 'model_config': True, 'train_config': True, 'sample_config': True}
    """
    return {
        name: path.is_file()
        for name, path in get_required_config_paths().items()
    }
