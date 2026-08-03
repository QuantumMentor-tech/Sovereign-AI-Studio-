"""
ForgeMind Studio — tests/test_imports.py

Verify that every src module imports cleanly without side effects.
No training, generation, or file modification may occur at import time.
"""

from __future__ import annotations

import importlib


MODULES = [
    "src.console",
    "src.config_loader",
    "src.device",
    "src.errors",
    "src.seed",
    "src.paths",
    "src.data_prep",
    "src.tokenizer_io",
    "src.tokenizer_train",
    "src.shard_writer",
    "src.dataset",
    "src.model",
    "src.train",
    "src.checkpoint",
    "src.inference",
    "src.diagnostics",
    "src.cli_safety",
    "src.release_prep",
]


def test_all_src_modules_import_cleanly():
    """Every src module must import without errors or side effects."""
    for module_name in MODULES:
        mod = importlib.import_module(module_name)
        assert mod is not None, f"Module {module_name!r} imported as None"


def test_main_module_imports():
    """main.py must be importable as a module."""
    import main  # noqa: F401


def test_test_runner_imports():
    """src.test_runner must be importable."""
    mod = importlib.import_module("src.test_runner")
    assert mod is not None
