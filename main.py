"""
ForgeMind Studio — main entry point.

Phase 5, Step 20: Streaming Output and Interactive Prompt Mode active.

Supported commands:
    python main.py                                  — default boot / status
    python main.py --status                         — full project readiness report
    python main.py --version                        — show version information
    python main.py --check-config                   — verify config files
    python main.py --check-model                    — validate model configuration
    python main.py --check-attention                — run causal self-attention smoke test
    python main.py --check-blocks                   — run MLP and Transformer block smoke tests
    python main.py --check-full-model               — run full LocalForgeSLM smoke test
    python main.py --check-training-setup           — run Phase 4 training setup readiness check
    python main.py --check-validation               — run validation readiness check (no training)
    python main.py --check-checkpoints              — validate checkpoint configuration
    python main.py --check-inference                — run inference setup check (no generation)
    python main.py --generate                       — run one greedy generation pass
    python main.py --interactive                    — start local interactive prompt mode
    python main.py --device                         — show compute device summary
    python main.py --seed <int>                     — set global random seed
    python main.py --mode prepare-data              — run full Phase 2 data pipeline
    python main.py --mode train                     — run training loop with validation + checkpoints
    python main.py --mode train --train-iters 2     — run N training iterations
    python main.py --resume-training                — resume training from checkpoint
    python main.py --resume-training --train-iters 4 — resume and train to iteration 4
    python main.py --mode sample                    — run generation (respects interactive_mode config)
    python main.py --mode diagnostics               — show unified control dashboard
    python main.py --debug                          — enable raw traceback printing
"""

from __future__ import annotations

import argparse
import sys
import traceback
from typing import Optional

# ---------------------------------------------------------------------------
# Project identity constants
# ---------------------------------------------------------------------------

PROJECT_NAME: str = "ForgeMind Studio"
ENGINE_NAME: str = "NanoText-Core"
PROJECT_VERSION: str = "0.1.0"
CURRENT_PHASE: str = "Phase 7"
CURRENT_STEP: str = "Step 27"
CURRENT_STEP_NAME: str = "Release Documentation and Packaging Prep"


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser.

    Returns:
        argparse.ArgumentParser: Configured parser with all supported flags.
    """
    parser = argparse.ArgumentParser(
        prog="main.py",
        description=(
            f"{PROJECT_NAME} — Offline Small Language Model Training Toolkit\n"
            f"Engine: {ENGINE_NAME}  |  Version: {PROJECT_VERSION}"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "examples:\n"
            "  python main.py                                  boot and show status\n"
            "  python main.py --version                        show version info\n"
            "  python main.py --status                         full readiness report\n"
            "  python main.py --check-config                   validate config files\n"
            "  python main.py --check-training-setup           run training setup check\n"
            "  python main.py --check-validation               run validation check\n"
            "  python main.py --check-checkpoints              validate checkpoint config\n"
            "  python main.py --check-inference                run inference setup check\n"
            "  python main.py --generate                       run sampled generation\n"
            "  python main.py --interactive                    start interactive mode\n"
            "  python main.py --dashboard                      show project dashboard\n"
            "  python main.py --health-check                   deep health checks\n"
            "  python main.py --repair-plan                    safe repair suggestions\n"
            "  python main.py --export-diagnostics             export diagnostics reports\n"
            "  python main.py --device                         show compute device\n"
            "  python main.py --seed 1337                      set global random seed\n"
            "  python main.py --mode prepare-data              run data pipeline\n"
            "  python main.py --mode train                     run training loop\n"
            "  python main.py --mode train --train-iters 2     run 2 iterations\n"
            "  python main.py --resume-training --train-iters 4 resume to iter 4\n"
            "  python main.py --mode sample                    run generation\n"
            "  python main.py --mode diagnostics               show project dashboard\n"
        ),
    )

    parser.add_argument(
        "--version",
        action="store_true",
        help="show project name, engine, and version then exit",
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="show full project readiness report",
    )
    parser.add_argument(
        "--check-config",
        action="store_true",
        dest="check_config",
        help="verify config files exist and pass basic consistency checks",
    )
    parser.add_argument(
        "--check-model",
        action="store_true",
        dest="check_model",
        help="validate model configuration and print architecture summary",
    )
    parser.add_argument(
        "--check-attention",
        action="store_true",
        dest="check_attention",
        help="run causal self-attention smoke test",
    )
    parser.add_argument(
        "--check-blocks",
        action="store_true",
        dest="check_blocks",
        help="run MLP and Transformer block smoke tests",
    )
    parser.add_argument(
        "--check-full-model",
        action="store_true",
        dest="check_full_model",
        help="run full LocalForgeSLM forward pass and loss smoke test",
    )
    parser.add_argument(
        "--check-training-setup",
        action="store_true",
        dest="check_training_setup",
        help="run Phase 4 training setup readiness check",
    )
    parser.add_argument(
        "--check-validation",
        action="store_true",
        dest="check_validation",
        help="run validation readiness check without performing any training",
    )
    parser.add_argument(
        "--check-checkpoints",
        action="store_true",
        dest="check_checkpoints",
        help="validate checkpoint configuration without saving or loading weights",
    )
    parser.add_argument(
        "--check-inference",
        action="store_true",
        dest="check_inference",
        help="run local inference setup and checkpoint loading check (no text generation)",
    )
    parser.add_argument(
        "--generate",
        action="store_true",
        dest="generate",
        help="run one basic greedy text generation pass from sample_config",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        dest="interactive",
        help="start local interactive prompt mode",
    )
    parser.add_argument(
        "--dashboard",
        action="store_true",
        dest="dashboard",
        help="show ForgeMind Studio unified project control dashboard",
    )
    parser.add_argument(
        "--health-check",
        action="store_true",
        dest="health_check",
        help="run deep read-only ForgeMind Studio health checks",
    )
    parser.add_argument(
        "--repair-plan",
        action="store_true",
        dest="repair_plan",
        help="show safe read-only repair suggestions based on deep health checks",
    )
    parser.add_argument(
        "--release-prep",
        action="store_true",
        dest="release_prep",
        help="show read-only release preparation checklist",
    )
    parser.add_argument(
        "--export-diagnostics",
        action="store_true",
        dest="export_diagnostics",
        help="export local diagnostics reports to reports/diagnostics/",
    )
    parser.add_argument(
        "--export-format",
        dest="export_format",
        choices=["json", "markdown", "all"],
        default="all",
        help="diagnostics export format: json, markdown, or all (default: all)",
    )
    parser.add_argument(
        "--run-tests",
        action="store_true",
        dest="run_tests",
        help="run ForgeMind Studio pytest test suite",
    )
    parser.add_argument(
        "--smoke-tests",
        action="store_true",
        dest="smoke_tests",
        help="run only smoke tests (fast, no artifacts required)",
    )
    parser.add_argument(
        "--test-verbose",
        action="store_true",
        dest="test_verbose",
        help="run tests with verbose pytest output",
    )
    parser.add_argument(
        "--resume-training",
        action="store_true",
        dest="resume_training",
        help="resume training from the configured checkpoint path",
    )
    parser.add_argument(
        "--device",
        action="store_true",
        help="show compute device detection summary (CUDA / MPS / CPU)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        metavar="INT",
        help="set global random seed across Python, NumPy, and PyTorch",
    )
    parser.add_argument(
        "--mode",
        choices=["prepare-data", "train", "sample", "diagnostics"],
        default=None,
        metavar="MODE",
        help=(
            "run a project mode — choices: "
            "prepare-data | train | sample | diagnostics  "
            "(all are Coming Soon in Phase 1)"
        ),
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="print full Python traceback on errors instead of clean panels",
    )
    parser.add_argument(
        "--train-iters",
        type=int,
        default=None,
        metavar="N",
        dest="train_iters",
        help=(
            "override max training iterations for smoke runs "
            "(e.g. --train-iters 2 runs exactly 2 iterations)"
        ),
    )

    return parser


# ---------------------------------------------------------------------------
# Import guard — Rich and src utilities
# ---------------------------------------------------------------------------


def _import_console():
    """Import and return console helpers, with a plain fallback on failure."""
    try:
        from src.console import (
            print_banner,
            print_success,
            print_warning,
            print_error,
            print_info,
            print_config_table,
            print_status_table,
            safe_print_step,
        )
        return (
            print_banner,
            print_success,
            print_warning,
            print_error,
            print_info,
            print_config_table,
            print_status_table,
            safe_print_step,
        )
    except ImportError as exc:
        print(f"[STARTUP ERROR] Cannot import src.console: {exc}")
        print("Install dependencies first:  pip install -r requirements.txt")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Command implementations
# ---------------------------------------------------------------------------


def show_version() -> None:
    """Print a version/identity table and return."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    print_banner()
    print_config_table(
        "ForgeMind Studio — Version",
        {
            "Project":       PROJECT_NAME,
            "Engine":        ENGINE_NAME,
            "Version":       PROJECT_VERSION,
            "Current Phase": CURRENT_PHASE,
            "Current Step":  CURRENT_STEP,
            "Step Name":     CURRENT_STEP_NAME,
        },
    )


def show_status() -> None:
    """Print the full project readiness report."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    from src.paths import ensure_core_directories, check_required_config_files
    from src.config_loader import load_all_configs, validate_basic_config_consistency
    from src.device import get_device_summary
    from src.seed import set_global_seed
    from src.errors import format_exception_message

    # Banner
    print_banner()

    # Ensure directories
    try:
        ensure_core_directories()
    except Exception as exc:
        print_error(
            format_exception_message(exc),
            tip="Check that the project folder structure is intact.",
        )
        return

    # Config file presence
    raw_status = check_required_config_files()
    display_status = {
        "config/data_config.json":   raw_status.get("data_config", False),
        "config/model_config.json":  raw_status.get("model_config", False),
        "config/train_config.json":  raw_status.get("train_config", False),
        "config/sample_config.json": raw_status.get("sample_config", False),
    }
    print_status_table(display_status)

    missing = [name for name, ok in display_status.items() if not ok]
    if missing:
        print_error(
            "One or more required config files are missing.",
            tip=(
                "Restore missing files from Phase 1 Step 2, "
                "or check the config/ folder manually."
            ),
        )
        # Continue to show device / seed even if configs are missing

    # Config loading and consistency
    configs: dict = {}
    if not missing:
        try:
            configs = load_all_configs()
            warnings = validate_basic_config_consistency(configs)
            if warnings:
                for w in warnings:
                    print_warning(w)
            else:
                print_info("Config consistency: all checks passed.")
        except Exception as exc:
            print_error(
                format_exception_message(exc),
                tip="Fix the JSON syntax in the affected config file and try again.",
            )

    # Device summary
    try:
        device_summary = get_device_summary()
        print_config_table("Compute Device", device_summary)
    except Exception as exc:
        print_warning(f"Device detection failed: {exc}")

    # Seed setup
    try:
        seed_value: int = configs.get("train", {}).get("random_seed", 1337)
        seed_report = set_global_seed(seed_value)
        print_config_table("Seed Setup", seed_report)
    except Exception as exc:
        print_warning(f"Seed setup failed: {exc}")

    # Readiness summary
    print_success(f"{CURRENT_PHASE}, {CURRENT_STEP} — {CURRENT_STEP_NAME} is ready.")

    print_info(
        "Current Feature Readiness\n\n"
        "  [green]Ready:[/green]\n"
        "    ✅  Workspace foundation\n"
        "    ✅  JSON configs\n"
        "    ✅  Shared utility modules\n"
        "    ✅  Basic CLI boot shell\n"
        "    ✅  Text discovery and cleaning  (Phase 2, Step 5)\n"
        "    ✅  Custom BPE tokenizer training  (Phase 2, Step 6)\n"
        "    ✅  Binary token shard generation  (Phase 2, Step 7)\n"
        "    ✅  Memmap batch loading  (Phase 2, Step 8)\n"
        "    ✅  Model config validation  (Phase 3, Step 9)\n"
        "    ✅  Causal self-attention  (Phase 3, Step 10)\n"
        "    ✅  MLP module  (Phase 3, Step 11)\n"
        "    ✅  Transformer block  (Phase 3, Step 11)\n"
        "    ✅  Full LocalForgeSLM forward pass  (Phase 3, Step 12)\n"
        "    ✅  Cross-entropy loss calculation  (Phase 3, Step 12)\n"
        "    ✅  Training setup readiness check  (Phase 4, Step 13)\n"
        "    ✅  Training loop  (Phase 4, Step 14)\n"
        "    ✅  Gradient accumulation  (Phase 4, Step 14)\n"
        "    ✅  Cosine LR schedule with warmup  (Phase 4, Step 14)\n"
        "    ✅  Training JSONL logs  (Phase 4, Step 14)\n"
        "    ✅  Validation loop  (Phase 4, Step 15)\n"
        "    ✅  Train and validation JSONL logs  (Phase 4, Step 15)\n"
        "    ✅  Overfitting warning checks  (Phase 4, Step 15)\n"
        "    ✅  Latest checkpoint saving  (Phase 4, Step 16)\n"
        "    ✅  Best checkpoint saving  (Phase 4, Step 16)\n"
        "    ✅  Resume training  (Phase 4, Step 16)\n"
        "    ✅  Optional safetensors model export  (Phase 4, Step 16)\n"
        "    ✅  Local inference setup check  (Phase 5, Step 17)\n"
        "    ✅  Tokenizer loading for inference  (Phase 5, Step 17)\n"
        "    ✅  Checkpoint loading for inference  (Phase 5, Step 17)\n"
        "    ✅  Prompt encoding  (Phase 5, Step 17)\n"
        "    ✅  Forward logits check  (Phase 5, Step 17)\n"
        "    ✅  Greedy autoregressive generation  (Phase 5, Step 18)\n"
        "    ✅  Temperature sampling  (Phase 5, Step 19)\n"
        "    ✅  Top-k sampling  (Phase 5, Step 19)\n"
        "    ✅  Top-p nucleus sampling  (Phase 5, Step 19)\n"
        "    ✅  Repetition penalty  (Phase 5, Step 19)\n"
        "    ✅  Streaming output  (Phase 5, Step 20)\n"
        "    ✅  Typewriter delay  (Phase 5, Step 20)\n"
        "    ✅  Interactive prompt mode  (Phase 5, Step 20)\n"
        "    ✅  Unified control dashboard  (Phase 6, Step 21)\n"
        "    ✅  Config status dashboard  (Phase 6, Step 21)\n"
        "    ✅  Data artifact status dashboard  (Phase 6, Step 21)\n"
        "    ✅  Checkpoint status dashboard  (Phase 6, Step 21)\n"
        "    ✅  Training log status dashboard  (Phase 6, Step 21)\n"
        "    ✅  Inference command dashboard  (Phase 6, Step 21)\n"
        "    ✅  Deep config health checks  (Phase 6, Step 22)\n"
        "    ✅  Tokenizer health checks  (Phase 6, Step 22)\n"
        "    ✅  Shard metadata health checks  (Phase 6, Step 22)\n"
        "    ✅  Binary shard read checks  (Phase 6, Step 22)\n"
        "    ✅  Checkpoint payload checks  (Phase 6, Step 22)\n"
        "    ✅  Training log JSONL checks  (Phase 6, Step 22)\n"
        "    ✅  Inference readiness checks  (Phase 6, Step 22)\n"
        "    ✅  Safe repair suggestions  (Phase 6, Step 23)\n"
        "    ✅  Repair plan by category  (Phase 6, Step 23)\n"
        "    ✅  Risk notes and manual steps  (Phase 6, Step 23)\n"
        "    ✅  Local diagnostics export  (Phase 6, Step 24)\n"
        "    ✅  JSON report export  (Phase 6, Step 24)\n"
        "    ✅  Markdown report export  (Phase 6, Step 24)\n"
        "    ✅  Pytest foundation  (Phase 7, Step 25)\n"
        "    ✅  Import safety tests  (Phase 7, Step 25)\n"
        "    ✅  Config tests  (Phase 7, Step 25)\n"
        "    ✅  Model smoke tests  (Phase 7, Step 25)\n"
        "    ✅  Diagnostics helper tests  (Phase 7, Step 25)\n"
        "    ✅  CLI smoke tests  (Phase 7, Step 25)\n"
        "    ✅  Test runner  (Phase 7, Step 25)\n\n"
        "  [yellow]Coming Soon:[/yellow]\n"
        "    ⏳  Package build validation  (Phase 7)\n"
        "    ⏳  Release archive creation  (Phase 7)\n"
        "    ⏳  Installer guidance  (Phase 7)\n"
        "    ⏳  Optional repair execution  (future)\n"
        "    ⏳  VRAM estimator  (future)\n"
        "    ⏳  Chat memory  (future)"
    )

    print_info(
        "Useful Commands\n\n"
        "  python main.py --status\n"
        "  python main.py --check-config\n"
        "  python main.py --check-training-setup\n"
        "  python main.py --check-validation\n"
        "  python main.py --check-checkpoints\n"
        "  python main.py --check-inference\n"
        "  python main.py --generate\n"
        "  python main.py --interactive\n"
        "  python main.py --dashboard\n"
        "  python main.py --health-check\n"
        "  python main.py --repair-plan\n"
        "  python main.py --export-diagnostics\n"
        "  python main.py --device\n"
        "  python main.py --seed 1337\n"
        "  python main.py --mode prepare-data\n"
        "  python main.py --mode train --train-iters 2\n"
        "  python main.py --mode train\n"
        "  python main.py --resume-training --train-iters 4\n"
        "  python main.py --mode sample\n"
        "  python main.py --mode diagnostics"
    )


def check_model_command() -> None:
    """Run the model configuration check and print the architecture summary."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.model import run_model_config_check
        from src.errors import format_exception_message
    except ImportError as exc:
        print_error(
            f"Cannot import src.model: {exc}",
            tip="Make sure src/model.py exists and PyTorch is installed.",
        )
        return

    try:
        run_model_config_check()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip="Fix the model config issue and try again.",
        )


def check_attention_command() -> None:
    """Run the causal self-attention smoke test."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.model import run_attention_smoke_test
    except ImportError as exc:
        print_error(
            f"Cannot import src.model: {exc}",
            tip="Make sure src/model.py exists and PyTorch is installed.",
        )
        return

    try:
        run_attention_smoke_test()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip="Check the model config and PyTorch installation.",
        )


def check_blocks_command() -> None:
    """Run MLP and Transformer block smoke tests."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.model import run_mlp_smoke_test, run_block_smoke_test
    except ImportError as exc:
        print_error(
            f"Cannot import src.model: {exc}",
            tip="Make sure src/model.py exists and PyTorch is installed.",
        )
        return

    try:
        run_mlp_smoke_test()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip="Fix the MLP issue above and try again.",
        )
        return

    try:
        run_block_smoke_test()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip="Fix the Transformer block issue above and try again.",
        )


def check_full_model_command() -> None:
    """Run the full LocalForgeSLM forward pass and loss smoke test."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.model import (
            run_full_model_smoke_test,
            run_dataset_batch_model_smoke_test,
        )
    except ImportError as exc:
        print_error(
            f"Cannot import src.model: {exc}",
            tip="Make sure src/model.py exists and PyTorch is installed.",
        )
        return

    try:
        run_full_model_smoke_test()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip="Check model config and PyTorch installation.",
        )
        return

    try:
        result = run_dataset_batch_model_smoke_test()
        if result.get("skipped"):
            print_info(
                "Dataset batch smoke test skipped (shards not found). "
                "Run  python main.py --mode prepare-data  to generate shards."
            )
    except Exception as exc:
        from src.errors import format_exception_message
        print_warning(
            f"Dataset batch smoke test failed: {format_exception_message(exc)}"
        )


def check_training_setup_command() -> None:
    """Run the Phase 4 training setup readiness check."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.train import run_training_setup_check
    except ImportError as exc:
        print_error(
            f"Cannot import src.train: {exc}",
            tip="Make sure src/train.py exists and dependencies are installed.",
        )
        return

    try:
        run_training_setup_check()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip="Fix the training setup issue above and try again.",
        )


def check_inference_command() -> None:
    """Run the Phase 5 inference setup and checkpoint loading check."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.inference import run_inference_setup_check
    except ImportError as exc:
        print_error(
            f"Cannot import src.inference: {exc}",
            tip="Make sure src/inference.py exists and dependencies are installed.",
        )
        return

    try:
        run_inference_setup_check()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip=(
                "Fix the inference issue above and try again.\n"
                "Run  python main.py --mode train --train-iters 2  to create a checkpoint first.\n"
                "Run  python main.py --mode prepare-data  if the tokenizer is missing."
            ),
        )


def test_runner_command(smoke_only: bool = False, verbose: bool = False) -> int:
    """Run the ForgeMind Studio pytest test suite."""
    try:
        from src.test_runner import run_tests
    except ImportError as exc:
        try:
            from src.console import print_error
            print_error(
                f"Cannot import src.test_runner: {exc}",
                tip="Make sure src/test_runner.py exists and dependencies are installed.",
            )
        except Exception:
            print(f"[ERROR] Cannot import src.test_runner: {exc}")
        return 1

    return run_tests(smoke_only=smoke_only, verbose=verbose)


def release_prep_command() -> None:
    """Show the read-only release preparation checklist."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.release_prep import run_release_prep_check
    except ImportError as exc:
        print_error(
            f"Cannot import src.release_prep: {exc}",
            tip="Make sure src/release_prep.py exists.",
        )
        return

    try:
        run_release_prep_check()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(format_exception_message(exc), tip="Fix the issue above.")


def export_diagnostics_command(export_format: str = "all") -> None:
    """Export local diagnostics reports."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.diagnostics import run_diagnostics_export
    except ImportError as exc:
        print_error(
            f"Cannot import src.diagnostics: {exc}",
            tip="Make sure src/diagnostics.py exists and dependencies are installed.",
        )
        return

    try:
        run_diagnostics_export(export_format=export_format)
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip="Fix the issue above and retry.",
        )


def repair_plan_command() -> None:
    """Show safe read-only repair suggestions based on deep health checks."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.diagnostics import run_safe_repair_plan
    except ImportError as exc:
        print_error(
            f"Cannot import src.diagnostics: {exc}",
            tip="Make sure src/diagnostics.py exists and dependencies are installed.",
        )
        return

    try:
        run_safe_repair_plan()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip="Fix the issue above and retry.",
        )


def health_check_command() -> None:
    """Run deep read-only ForgeMind Studio health checks."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.diagnostics import run_deep_health_checks
    except ImportError as exc:
        print_error(
            f"Cannot import src.diagnostics: {exc}",
            tip="Make sure src/diagnostics.py exists and dependencies are installed.",
        )
        return

    try:
        run_deep_health_checks()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip="Fix the issue above and retry.",
        )


def dashboard_command() -> None:
    """Run the unified project control dashboard."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.diagnostics import run_unified_dashboard
    except ImportError as exc:
        print_error(
            f"Cannot import src.diagnostics: {exc}",
            tip="Make sure src/diagnostics.py exists and dependencies are installed.",
        )
        return

    try:
        run_unified_dashboard()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip="Fix the issue above and retry.",
        )


def interactive_command() -> None:
    """Start local interactive prompt mode."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.inference import run_interactive_prompt_mode
    except ImportError as exc:
        print_error(
            f"Cannot import src.inference: {exc}",
            tip="Make sure src/inference.py exists and dependencies are installed.",
        )
        return

    try:
        run_interactive_prompt_mode()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip=(
                "Fix the issue above and try again.\n"
                "Run  python main.py --check-inference  to verify setup first."
            ),
        )


def generate_command() -> None:
    """Run one sampled text generation pass (temperature/top-k/top-p)."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.inference import run_sampled_generation
    except ImportError as exc:
        print_error(
            f"Cannot import src.inference: {exc}",
            tip="Make sure src/inference.py exists and dependencies are installed.",
        )
        return

    try:
        run_sampled_generation()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip=(
                "Fix the generation issue above and try again.\n"
                "Run  python main.py --check-inference  to verify setup first.\n"
                "Run  python main.py --mode train --train-iters 2  to create a checkpoint."
            ),
        )


def check_checkpoints_command() -> None:
    """Run the Phase 4 checkpoint readiness check."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.checkpoint import run_checkpoint_readiness_check
    except ImportError as exc:
        print_error(
            f"Cannot import src.checkpoint: {exc}",
            tip="Make sure src/checkpoint.py exists and dependencies are installed.",
        )
        return

    try:
        run_checkpoint_readiness_check()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip="Fix the checkpoint config issue above and try again.",
        )


def resume_training_command(train_iters: int | None = None) -> None:
    """Resume training from the configured checkpoint."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.train import run_training_loop
    except ImportError as exc:
        print_error(
            f"Cannot import src.train: {exc}",
            tip="Make sure src/train.py exists and dependencies are installed.",
        )
        return

    try:
        run_training_loop(max_iters_override=train_iters, force_resume=True)
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip=(
                "Fix the resume issue above and try again.\n"
                "Run  python main.py --check-checkpoints  to verify checkpoint config.\n"
                "Run  python main.py --mode train --train-iters 2  to create a checkpoint first."
            ),
        )


def check_validation_command() -> None:
    """Run the Phase 4 validation readiness check (no training)."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    try:
        from src.train import run_validation_check
    except ImportError as exc:
        print_error(
            f"Cannot import src.train: {exc}",
            tip="Make sure src/train.py exists and dependencies are installed.",
        )
        return

    try:
        run_validation_check()
    except Exception as exc:
        from src.errors import format_exception_message
        print_error(
            format_exception_message(exc),
            tip=(
                "Fix the validation issue above and try again.\n"
                "Run  python main.py --check-training-setup  first to verify setup."
            ),
        )


def check_config_command() -> None:
    """Verify config file presence and basic consistency."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    from src.paths import check_required_config_files
    from src.config_loader import load_all_configs, validate_basic_config_consistency
    from src.errors import format_exception_message

    safe_print_step("config", "Checking configuration files…")

    # Presence check
    raw_status = check_required_config_files()
    display_status = {
        "config/data_config.json":   raw_status.get("data_config", False),
        "config/model_config.json":  raw_status.get("model_config", False),
        "config/train_config.json":  raw_status.get("train_config", False),
        "config/sample_config.json": raw_status.get("sample_config", False),
    }
    print_status_table(display_status)

    missing = [name for name, ok in display_status.items() if not ok]
    if missing:
        print_error(
            "Missing config files: " + ", ".join(missing),
            tip=(
                "Re-run Phase 1 Step 2 setup to restore config files, "
                "or manually recreate the missing files."
            ),
        )
        return

    # Load and consistency check
    try:
        configs = load_all_configs()
    except Exception as exc:
        print_error(
            format_exception_message(exc),
            tip="Fix the JSON syntax error shown above and try again.",
        )
        return

    warnings = validate_basic_config_consistency(configs)
    if warnings:
        for w in warnings:
            print_warning(w)
        print_warning(
            "Config consistency warnings found. "
            "Review the warnings above before training."
        )
    else:
        print_success(
            "Configuration files are present and basic consistency checks passed."
        )


def device_command() -> None:
    """Print the compute device detection summary."""
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    from src.device import get_device_summary

    safe_print_step("model", "Device Check")

    summary = get_device_summary()
    print_config_table("Compute Device", summary)

    selected = summary.get("selected_device", "cpu")
    if selected == "cuda":
        print_success("CUDA device is available for future acceleration.")
    elif selected == "mps":
        print_success("Apple Silicon MPS device is available for future acceleration.")
    else:
        print_warning(
            "CPU fallback is active. "
            "This is safe, but future model training may be slow."
        )


def seed_command(seed: int) -> None:
    """Set the global random seed and report the result.

    Args:
        seed: Integer seed value to apply.
    """
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    from src.seed import set_global_seed

    safe_print_step("config", f"Setting global random seed to {seed}…")

    seed_report = set_global_seed(seed)
    print_config_table("Seed Setup", seed_report)
    print_success(f"Global seed setup completed. (seed={seed})")


def handle_mode(mode: str, train_iters: int | None = None) -> None:
    """Route a pipeline mode to its implementation or a Coming Soon panel.

    ``prepare-data`` runs the Phase 2, Step 5 text cleaning pipeline.
    ``train`` runs the Phase 4 Step 14 real training loop.
    All other modes remain Coming Soon placeholders until their phases
    are implemented.

    Args:
        mode:        One of ``"prepare-data"``, ``"train"``, ``"sample"``,
                     ``"diagnostics"``.
        train_iters: Optional override for max training iterations.
                     Passed through to ``run_training_loop``.
    """
    (
        print_banner,
        print_success, print_warning, print_error, print_info,
        print_config_table, print_status_table, safe_print_step,
    ) = _import_console()

    # ------------------------------------------------------------------
    # prepare-data — Phase 2: Full Data Preparation Pipeline (Steps 5–8)
    # ------------------------------------------------------------------
    if mode == "prepare-data":
        safe_print_step("data", "Dataset Preparation Pipeline")

        try:
            from src.data_prep import run_text_cleaning_pipeline
            from src.tokenizer_train import run_tokenizer_training_pipeline
            from src.shard_writer import run_shard_generation_pipeline
            from src.dataset import run_batch_loader_smoke_test
        except ImportError as exc:
            print_error(
                f"Cannot import data pipeline modules: {exc}",
                tip="Make sure all src/ modules exist and dependencies are installed.",
            )
            return

        # Step 5 — Text cleaning
        try:
            run_text_cleaning_pipeline()
        except Exception as exc:
            from src.errors import format_exception_message
            print_error(
                format_exception_message(exc),
                tip="Fix the text cleaning issue above and try again.",
            )
            return

        # Step 6 — Tokenizer training
        try:
            run_tokenizer_training_pipeline()
        except Exception as exc:
            from src.errors import format_exception_message
            print_error(
                format_exception_message(exc),
                tip="Fix the tokenizer training issue above and try again.",
            )
            return

        # Step 7 — Shard generation
        try:
            run_shard_generation_pipeline()
        except Exception as exc:
            from src.errors import format_exception_message
            print_error(
                format_exception_message(exc),
                tip="Fix the shard generation issue above and try again.",
            )
            return

        # Step 8 — Memmap batch loader smoke test
        try:
            run_batch_loader_smoke_test()
        except Exception as exc:
            from src.errors import format_exception_message
            print_error(
                format_exception_message(exc),
                tip="Fix the batch loading issue above and try again.",
            )
            return

        print_success(
            "Phase 2 dataset pipeline is complete: cleaning, tokenizer training, "
            "shard generation, and memmap batch loading are ready."
        )
        print_warning(
            "Model architecture is not active yet. It begins in Phase 3."
        )
        return

    # ------------------------------------------------------------------
    # train — Phase 4 Step 14: Real Training Loop
    # ------------------------------------------------------------------
    if mode == "train":
        safe_print_step("training", "Local Training Loop")

        try:
            from src.train import run_training_loop
        except ImportError as exc:
            print_error(
                f"Cannot import src.train: {exc}",
                tip="Make sure src/train.py exists and dependencies are installed.",
            )
            return

        try:
            run_training_loop(max_iters_override=train_iters)
        except Exception as exc:
            from src.errors import format_exception_message
            print_error(
                format_exception_message(exc),
                tip=(
                    "Fix the training issue above and try again.\n"
                    "Run  python main.py --check-training-setup  to verify setup first."
                ),
            )
        return

    # ------------------------------------------------------------------
    # sample — Phase 5 Step 20: Config-driven mode (interactive or one-shot)
    # ------------------------------------------------------------------
    if mode == "sample":
        safe_print_step("inference", "💬 Text Generation")

        try:
            from src.inference import run_sample_mode_from_config
        except ImportError as exc:
            print_error(
                f"Cannot import src.inference: {exc}",
                tip="Make sure src/inference.py exists and dependencies are installed.",
            )
            return

        try:
            run_sample_mode_from_config()
        except Exception as exc:
            from src.errors import format_exception_message
            print_error(
                format_exception_message(exc),
                tip=(
                    "Fix the generation issue above and try again.\n"
                    "Run  python main.py --check-inference  to verify setup first.\n"
                    "Run  python main.py --mode train --train-iters 2  to create a checkpoint."
                ),
            )
        return

    # ------------------------------------------------------------------
    # diagnostics — Phase 6 Step 21: Unified Control Dashboard
    # ------------------------------------------------------------------
    if mode == "diagnostics":
        safe_print_step("validation", "🧭 ForgeMind Studio Control Dashboard")

        try:
            from src.diagnostics import run_unified_dashboard
        except ImportError as exc:
            print_error(
                f"Cannot import src.diagnostics: {exc}",
                tip="Make sure src/diagnostics.py exists and dependencies are installed.",
            )
            return

        try:
            run_unified_dashboard()
        except Exception as exc:
            from src.errors import format_exception_message
            print_error(
                format_exception_message(exc),
                tip="Fix the dashboard issue above and try again.",
            )
        return


# ---------------------------------------------------------------------------
# Default boot behavior (no arguments)
# ---------------------------------------------------------------------------


def _default_boot() -> None:
    """Run the default startup display when no arguments are provided."""
    show_status()


# ---------------------------------------------------------------------------
# Main entrypoint
# ---------------------------------------------------------------------------


def print_clean_exception(error: Exception, *, debug: bool = False) -> None:
    """Print a clean error panel, optionally with full traceback.

    Args:
        error: The exception to display.
        debug: If True, also prints the full Python traceback.
    """
    from src.errors import get_error_title, format_exception_message, get_recovery_hint
    title   = get_error_title(error)
    message = format_exception_message(error)
    hint    = get_recovery_hint(error)

    try:
        from src.console import print_error
        tip = hint or "Run again with --debug if you need the full traceback."
        print_error(f"{title}: {message}", tip=tip)
    except Exception:  # noqa: BLE001
        print(f"[{title}] {message}")
        if hint:
            print(f"  → {hint}")
        else:
            print("  Run again with --debug if you need the full traceback.")

    if debug:
        traceback.print_exc()


def main() -> int:
    """Parse CLI arguments, validate safety, route to the correct command.

    Returns:
        int: 0 on success, 1 on handled error.
    """
    parser = build_parser()
    args   = parser.parse_args()
    debug: bool = args.debug

    # ------------------------------------------------------------------
    # CLI safety validation — run before any command routing
    # ------------------------------------------------------------------
    try:
        from src.cli_safety import validate_cli_args, ensure_interactive_allowed
        validate_cli_args(args)
    except Exception as exc:  # CliUsageError or SafeModeError
        print_clean_exception(exc, debug=debug)
        return 1

    try:
        # Route to the correct command handler (ordered by importance)
        if args.version:
            show_version()

        elif args.status:
            show_status()

        elif args.run_tests:
            return test_runner_command(
                smoke_only = args.smoke_tests,
                verbose    = args.test_verbose,
            )

        elif args.dashboard:
            dashboard_command()

        elif args.health_check:
            health_check_command()

        elif args.repair_plan:
            repair_plan_command()

        elif args.release_prep:
            release_prep_command()

        elif args.export_diagnostics:
            export_diagnostics_command(export_format=args.export_format)

        elif args.check_config:
            check_config_command()

        elif args.check_model:
            check_model_command()

        elif args.check_attention:
            check_attention_command()

        elif args.check_blocks:
            check_blocks_command()

        elif args.check_full_model:
            check_full_model_command()

        elif args.check_training_setup:
            check_training_setup_command()

        elif args.check_validation:
            check_validation_command()

        elif args.check_checkpoints:
            check_checkpoints_command()

        elif args.check_inference:
            check_inference_command()

        elif args.generate:
            generate_command()

        elif args.interactive:
            # Guard: interactive mode requires a real terminal
            try:
                ensure_interactive_allowed()
            except Exception as exc:
                print_clean_exception(exc, debug=debug)
                return 1
            interactive_command()

        elif args.resume_training:
            resume_training_command(train_iters=args.train_iters)

        elif args.device:
            device_command()

        elif args.seed is not None:
            seed_command(args.seed)

        elif args.mode is not None:
            handle_mode(args.mode, train_iters=args.train_iters)

        else:
            _default_boot()

    except KeyboardInterrupt:
        print("\n[Interrupted by user]")
        return 1

    except Exception as exc:  # noqa: BLE001
        print_clean_exception(exc, debug=debug)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
