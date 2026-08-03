"""
ForgeMind Studio — diagnostics.py

Phase 6, Steps 21–22: Unified Control Dashboard and Deep Health Checks.

Step 21 — dashboard: shallow folder/config/artifact/module status tables,
           recommended next actions.

Step 22 — deep health: strict JSON config checks, required field checks,
           cross-config consistency, tokenizer loading, shard metadata,
           binary shard readability, checkpoint payload structure,
           training log JSONL checks, inference readiness.

What this module does NOT do:
  - Run training or validation
  - Generate text
  - Modify any project files
  - Implement automatic repair
  - Run tests or benchmarks

Run directly:
    python -m src.diagnostics            run dashboard (default)
    python -m src.diagnostics --dashboard run dashboard
    python -m src.diagnostics --health   run deep health checks
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.console import (
    print_config_table,
    print_error,
    print_info,
    print_success,
    print_warning,
    safe_print_step,
)
from src.errors import ValidationError
from src.paths import (
    PROJECT_ROOT,
    CONFIG_DIR,
    DATA_DIR,
    DATA_INPUT_DIR,
    DATA_PROCESSED_DIR,
    DATA_SHARDS_DIR,
    CHECKPOINT_DIR,
    LOG_DIR,
    DOCS_DIR,
    TESTS_DIR,
)

# ---------------------------------------------------------------------------
# Safe optional imports
# ---------------------------------------------------------------------------

try:
    import numpy as np
except ImportError:
    np = None  # type: ignore[assignment]

try:
    import torch
except ImportError:
    torch = None  # type: ignore[assignment]

# ---------------------------------------------------------------------------
# Report directory constants
# ---------------------------------------------------------------------------

REPORTS_DIR            = PROJECT_ROOT / "reports"
DIAGNOSTICS_REPORTS_DIR = REPORTS_DIR / "diagnostics"


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------


@dataclass
class DiagnosticStatus:
    """One item in the dashboard — a file, folder, module, or command.

    Attributes:
        name:        Human-readable label.
        status:      One of ``"ready"``, ``"missing"``, ``"warning"``,
                     ``"coming_soon"``, or ``"unknown"``.
        message:     Short explanation of the current status.
        path:        Relative POSIX path string, or ``None``.
        size_bytes:  File size in bytes, or ``None``.
    """

    name: str
    status: str
    message: str
    path: str | None = None
    size_bytes: int | None = None


@dataclass
class DashboardSummary:
    """Top-level numeric summary of project readiness.

    Attributes:
        project_name:       ``"ForgeMind Studio"``
        engine_name:        ``"NanoText-Core"``
        configs_ready:      Number of config files that loaded successfully.
        configs_total:      Total config files expected.
        data_ready:         Number of data/shard artifacts present.
        data_total:         Total data artifacts expected.
        checkpoints_ready:  Number of checkpoint files present.
        checkpoints_total:  Total checkpoint files tracked.
        logs_ready:         Number of log files present.
        logs_total:         Total log files tracked.
        overall_status:     One of ``"ready"``, ``"partial"``,
                            ``"needs_setup"``, or ``"unknown"``.
    """

    project_name: str
    engine_name: str
    configs_ready: int
    configs_total: int
    data_ready: int
    data_total: int
    checkpoints_ready: int
    checkpoints_total: int
    logs_ready: int
    logs_total: int
    overall_status: str


# ---------------------------------------------------------------------------
# Path helper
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


# ---------------------------------------------------------------------------
# Low-level status helpers
# ---------------------------------------------------------------------------


def get_file_status(
    *,
    name: str,
    path: Path,
    required: bool = True,
    ready_message: str = "Found.",
    missing_message: str = "Missing.",
) -> DiagnosticStatus:
    """Return a :class:`DiagnosticStatus` describing a single file.

    Args:
        name:            Human-readable label for the file.
        path:            Absolute path to inspect.
        required:        If ``True``, missing → ``"missing"`` status.
                         If ``False``, missing → ``"warning"`` status.
        ready_message:   Message when file is found.
        missing_message: Message when file is absent.

    Returns:
        DiagnosticStatus: Status without reading file contents.
    """
    if path.is_file():
        return DiagnosticStatus(
            name       = name,
            status     = "ready",
            message    = ready_message,
            path       = make_relative_path(path),
            size_bytes = path.stat().st_size,
        )

    return DiagnosticStatus(
        name    = name,
        status  = "missing" if required else "warning",
        message = missing_message,
        path    = make_relative_path(path),
    )


def get_directory_status(
    *,
    name: str,
    path: Path,
    required: bool = True,
) -> DiagnosticStatus:
    """Return a :class:`DiagnosticStatus` describing a single directory.

    Args:
        name:     Human-readable label.
        path:     Absolute path to inspect.
        required: If ``True``, missing → ``"missing"`` status.

    Returns:
        DiagnosticStatus: Status without reading directory contents.
    """
    if path.is_dir():
        return DiagnosticStatus(
            name    = name,
            status  = "ready",
            message = "Directory exists.",
            path    = make_relative_path(path),
        )

    return DiagnosticStatus(
        name    = name,
        status  = "missing" if required else "warning",
        message = "Directory missing.",
        path    = make_relative_path(path),
    )


def safe_load_json_preview(path: Path) -> dict[str, Any] | None:
    """Attempt a shallow JSON load for dashboard preview only.

    Args:
        path: Absolute path to a JSON file.

    Returns:
        dict: Parsed object, or ``None`` if file is absent or unparseable.
    """
    if not path.is_file():
        return None
    try:
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
        return data if isinstance(data, dict) else None
    except Exception:  # noqa: BLE001
        return None


# ---------------------------------------------------------------------------
# Collection functions
# ---------------------------------------------------------------------------


def collect_folder_statuses() -> list[DiagnosticStatus]:
    """Check all core project folders for existence."""
    folders = [
        ("config/",          CONFIG_DIR,        True),
        ("data/",            DATA_DIR,           True),
        ("data/input/",      DATA_INPUT_DIR,     True),
        ("data/processed/",  DATA_PROCESSED_DIR, True),
        ("data/shards/",     DATA_SHARDS_DIR,    True),
        ("checkpoints/",     CHECKPOINT_DIR,     True),
        ("logs/",            LOG_DIR,            True),
        ("docs/",            DOCS_DIR,           False),
        ("tests/",           TESTS_DIR,          False),
        ("src/",             PROJECT_ROOT / "src", True),
    ]
    return [
        get_directory_status(name=name, path=path, required=req)
        for name, path, req in folders
    ]


def collect_config_statuses() -> list[DiagnosticStatus]:
    """Check all four required config JSON files."""
    configs = [
        ("data_config.json",   CONFIG_DIR / "data_config.json"),
        ("model_config.json",  CONFIG_DIR / "model_config.json"),
        ("train_config.json",  CONFIG_DIR / "train_config.json"),
        ("sample_config.json", CONFIG_DIR / "sample_config.json"),
    ]
    results: list[DiagnosticStatus] = []
    for label, path in configs:
        if not path.is_file():
            results.append(DiagnosticStatus(
                name    = label,
                status  = "missing",
                message = "Missing required config file.",
                path    = make_relative_path(path),
            ))
            continue

        data = safe_load_json_preview(path)
        if data is None:
            results.append(DiagnosticStatus(
                name       = label,
                status     = "warning",
                message    = "Found but JSON could not be parsed.",
                path       = make_relative_path(path),
                size_bytes = path.stat().st_size,
            ))
        else:
            results.append(DiagnosticStatus(
                name       = label,
                status     = "ready",
                message    = "Found and JSON-readable.",
                path       = make_relative_path(path),
                size_bytes = path.stat().st_size,
            ))
    return results


def collect_data_artifact_statuses() -> list[DiagnosticStatus]:
    """Check processed data files, tokenizer, and shard artifacts."""
    artifacts = [
        # (name, path, required, ready_msg, missing_msg)
        (
            "corpus_clean.txt",
            DATA_PROCESSED_DIR / "corpus_clean.txt",
            False,
            "Cleaned corpus found.",
            "Cleaned corpus missing. Run prepare-data.",
        ),
        (
            "cleaning_report.json",
            DATA_PROCESSED_DIR / "cleaning_report.json",
            False,
            "Cleaning report found.",
            "Cleaning report missing.",
        ),
        (
            "tokenizer.json",
            DATA_PROCESSED_DIR / "tokenizer.json",
            True,
            "BPE tokenizer found.",
            "Tokenizer missing. Run python main.py --mode prepare-data.",
        ),
        (
            "tokenizer_report.json",
            DATA_PROCESSED_DIR / "tokenizer_report.json",
            False,
            "Tokenizer report found.",
            "Tokenizer report missing.",
        ),
        (
            "train.bin",
            DATA_SHARDS_DIR / "train.bin",
            True,
            "Training shard found.",
            "Training shard missing. Run python main.py --mode prepare-data.",
        ),
        (
            "val.bin",
            DATA_SHARDS_DIR / "val.bin",
            True,
            "Validation shard found.",
            "Validation shard missing. Run python main.py --mode prepare-data.",
        ),
        (
            "meta.json",
            DATA_SHARDS_DIR / "meta.json",
            True,
            "Shard metadata found.",
            "Shard metadata missing. Run python main.py --mode prepare-data.",
        ),
        (
            "shard_report.json",
            DATA_SHARDS_DIR / "shard_report.json",
            False,
            "Shard report found.",
            "Shard report missing.",
        ),
    ]
    return [
        get_file_status(
            name            = name,
            path            = path,
            required        = req,
            ready_message   = ready,
            missing_message = missing,
        )
        for name, path, req, ready, missing in artifacts
    ]


def collect_checkpoint_statuses() -> list[DiagnosticStatus]:
    """Check checkpoint files (.pt and .safetensors)."""
    checkpoints = [
        (
            "latest.pt",
            CHECKPOINT_DIR / "latest.pt",
            "Latest resume checkpoint exists.",
            "Latest checkpoint missing. Train first: python main.py --mode train --train-iters 2.",
        ),
        (
            "best.pt",
            CHECKPOINT_DIR / "best.pt",
            "Best checkpoint exists.",
            "Best checkpoint missing. It appears after validation loss improves.",
        ),
        (
            "latest.safetensors",
            CHECKPOINT_DIR / "latest.safetensors",
            "Latest safetensors export exists.",
            "Latest safetensors missing (optional model-only export).",
        ),
        (
            "best.safetensors",
            CHECKPOINT_DIR / "best.safetensors",
            "Best safetensors export exists.",
            "Best safetensors missing (optional model-only export).",
        ),
    ]
    return [
        get_file_status(
            name            = name,
            path            = path,
            required        = False,   # checkpoints are warnings, not fatal
            ready_message   = ready,
            missing_message = missing,
        )
        for name, path, ready, missing in checkpoints
    ]


def collect_log_statuses() -> list[DiagnosticStatus]:
    """Check training log file."""
    log_path = LOG_DIR / "train_log.jsonl"
    return [
        get_file_status(
            name            = "train_log.jsonl",
            path            = log_path,
            required        = False,
            ready_message   = "Training log exists.",
            missing_message = "Training log missing. It appears after training starts.",
        )
    ]


def collect_model_statuses() -> list[DiagnosticStatus]:
    """Shallow check: can model architecture modules be imported?"""
    try:
        from src.model import (  # noqa: F401
            LocalForgeConfig,
            LocalForgeSLM,
            CausalSelfAttention,
        )
        return [DiagnosticStatus(
            name    = "Model architecture modules",
            status  = "ready",
            message = "LocalForgeConfig, LocalForgeSLM, CausalSelfAttention are importable.",
        )]
    except Exception as exc:  # noqa: BLE001
        return [DiagnosticStatus(
            name    = "Model architecture modules",
            status  = "warning",
            message = f"Model architecture modules could not be imported: {type(exc).__name__}.",
        )]


def collect_training_statuses() -> list[DiagnosticStatus]:
    """Shallow check: can training engine commands be imported?"""
    try:
        from src.train import (  # noqa: F401
            run_training_setup_check,
            run_training_loop,
            run_validation_check,
        )
        return [DiagnosticStatus(
            name    = "Training engine commands",
            status  = "ready",
            message = "run_training_setup_check, run_training_loop, run_validation_check are importable.",
        )]
    except Exception as exc:  # noqa: BLE001
        return [DiagnosticStatus(
            name    = "Training engine commands",
            status  = "warning",
            message = f"Training engine commands could not be imported: {type(exc).__name__}.",
        )]


def collect_inference_statuses() -> list[DiagnosticStatus]:
    """Shallow check: can inference commands be imported? Also preview sample config."""
    statuses: list[DiagnosticStatus] = []

    # Module importability check
    try:
        from src.inference import (  # noqa: F401
            run_inference_setup_check,
            run_sampled_generation,
            run_interactive_prompt_mode,
        )
        statuses.append(DiagnosticStatus(
            name    = "Inference commands",
            status  = "ready",
            message = "run_inference_setup_check, run_sampled_generation, run_interactive_prompt_mode are importable.",
        ))
    except Exception as exc:  # noqa: BLE001
        statuses.append(DiagnosticStatus(
            name    = "Inference commands",
            status  = "warning",
            message = f"Inference commands could not be imported: {type(exc).__name__}.",
        ))

    # Shallow sample config preview
    sc_path = CONFIG_DIR / "sample_config.json"
    sc_data = safe_load_json_preview(sc_path)
    if sc_data is not None:
        ckpt  = sc_data.get("checkpoint_path", "N/A")
        tok   = sc_data.get("tokenizer_path",  "N/A")
        imode = sc_data.get("interactive_mode", "N/A")
        strm  = sc_data.get("stream_output",    "N/A")
        statuses.append(DiagnosticStatus(
            name    = "sample_config.json preview",
            status  = "ready",
            message = (
                f"checkpoint_path={ckpt}  |  tokenizer_path={tok}  "
                f"|  interactive_mode={imode}  |  stream_output={strm}"
            ),
            path = make_relative_path(sc_path),
        ))
    else:
        statuses.append(DiagnosticStatus(
            name    = "sample_config.json preview",
            status  = "warning",
            message = "sample_config.json missing or unreadable.",
            path    = make_relative_path(sc_path),
        ))

    return statuses


def collect_command_statuses() -> list[DiagnosticStatus]:
    """Return a list of available user commands as DiagnosticStatus entries."""
    commands = [
        ("python main.py --status",                    "Show full project readiness report."),
        ("python main.py --mode prepare-data",         "Run full Phase 2 data pipeline."),
        ("python main.py --check-full-model",          "Run LocalForgeSLM forward pass smoke test."),
        ("python main.py --check-training-setup",      "Validate training setup readiness."),
        ("python main.py --check-validation",          "Run validation readiness check (no training)."),
        ("python main.py --check-checkpoints",         "Validate checkpoint configuration."),
        ("python main.py --mode train --train-iters 2","Run 2 training iterations with validation."),
        ("python main.py --check-inference",           "Run inference setup check (no generation)."),
        ("python main.py --generate",                  "Run one-shot sampled text generation."),
        ("python main.py --interactive",               "Start local interactive prompt mode."),
        ("python main.py --mode diagnostics",          "Show this dashboard."),
    ]
    return [
        DiagnosticStatus(name=cmd, status="ready", message=purpose)
        for cmd, purpose in commands
    ]


# ---------------------------------------------------------------------------
# Dashboard summary builder
# ---------------------------------------------------------------------------


def build_dashboard_summary(
    *,
    config_statuses: list[DiagnosticStatus],
    data_statuses: list[DiagnosticStatus],
    checkpoint_statuses: list[DiagnosticStatus],
    log_statuses: list[DiagnosticStatus],
) -> DashboardSummary:
    """Compute top-level counts and overall status from collected statuses."""
    configs_ready     = sum(1 for s in config_statuses     if s.status == "ready")
    data_ready        = sum(1 for s in data_statuses        if s.status == "ready")
    checkpoints_ready = sum(1 for s in checkpoint_statuses if s.status == "ready")
    logs_ready        = sum(1 for s in log_statuses         if s.status == "ready")

    configs_total     = len(config_statuses)
    data_total        = len(data_statuses)
    checkpoints_total = len(checkpoint_statuses)
    logs_total        = len(log_statuses)

    # Determine overall status
    if configs_ready < configs_total:
        overall = "needs_setup"
    else:
        # Required data: tokenizer + train.bin + val.bin + meta.json (indices 2,4,5,6)
        required_data_names = {"tokenizer.json", "train.bin", "val.bin", "meta.json"}
        required_data_ready = all(
            s.status == "ready"
            for s in data_statuses
            if s.name in required_data_names
        )
        if not required_data_ready:
            overall = "partial"
        elif checkpoints_ready == 0:
            overall = "partial"
        else:
            overall = "ready"

    return DashboardSummary(
        project_name       = "ForgeMind Studio",
        engine_name        = "NanoText-Core",
        configs_ready      = configs_ready,
        configs_total      = configs_total,
        data_ready         = data_ready,
        data_total         = data_total,
        checkpoints_ready  = checkpoints_ready,
        checkpoints_total  = checkpoints_total,
        logs_ready         = logs_ready,
        logs_total         = logs_total,
        overall_status     = overall,
    )


# ---------------------------------------------------------------------------
# Dashboard printers
# ---------------------------------------------------------------------------

_STATUS_ICONS = {
    "ready":       "✅ ready",
    "missing":     "❌ missing",
    "warning":     "⚠️  warning",
    "coming_soon": "🕒 coming soon",
    "unknown":     "❔ unknown",
}


def print_status_table(title: str, statuses: list[DiagnosticStatus]) -> None:
    """Print a Rich-friendly table of diagnostic statuses.

    Args:
        title:    Table title string.
        statuses: List of :class:`DiagnosticStatus` items to display.
    """
    rows: dict[str, str] = {}
    for s in statuses:
        icon = _STATUS_ICONS.get(s.status, s.status)
        detail = s.message
        if s.path:
            detail = f"{s.message}  [{s.path}]"
        if s.size_bytes is not None:
            detail += f"  ({s.size_bytes:,} bytes)"
        rows[s.name] = f"{icon} — {detail}"
    print_config_table(title, rows)


def print_dashboard_summary(summary: DashboardSummary) -> None:
    """Print the top-level numeric summary table."""
    icon = _STATUS_ICONS.get(summary.overall_status, summary.overall_status)
    print_config_table(
        "Project Status Overview",
        {
            "Project":          summary.project_name,
            "Engine":           summary.engine_name,
            "Configs":          f"{summary.configs_ready}/{summary.configs_total} ready",
            "Data Artifacts":   f"{summary.data_ready}/{summary.data_total} ready",
            "Checkpoints":      f"{summary.checkpoints_ready}/{summary.checkpoints_total} ready",
            "Logs":             f"{summary.logs_ready}/{summary.logs_total} ready",
            "Overall Status":   icon,
        },
    )


# ---------------------------------------------------------------------------
# Recommended next actions
# ---------------------------------------------------------------------------


def get_recommended_next_actions(
    *,
    config_statuses: list[DiagnosticStatus],
    data_statuses: list[DiagnosticStatus],
    checkpoint_statuses: list[DiagnosticStatus],
    log_statuses: list[DiagnosticStatus],
) -> list[str]:
    """Return a prioritised list of recommended next actions.

    All recommendations are informational only — nothing is executed.
    """
    actions: list[str] = []

    # 1. Missing configs
    missing_configs = [s for s in config_statuses if s.status == "missing"]
    if missing_configs:
        names = ", ".join(s.name for s in missing_configs)
        actions.append(
            f"Restore missing config files ({names}) or re-run Phase 1 setup."
        )

    # 2. Missing tokenizer or shards
    required_data_names = {"tokenizer.json", "train.bin", "val.bin", "meta.json"}
    missing_data = [
        s for s in data_statuses
        if s.name in required_data_names and s.status != "ready"
    ]
    if missing_data:
        actions.append(
            "Run  python main.py --mode prepare-data  "
            "to generate the tokenizer and binary shards."
        )

    # 3. No checkpoints yet
    checkpoints_ready = sum(1 for s in checkpoint_statuses if s.status == "ready")
    if checkpoints_ready == 0 and not missing_data and not missing_configs:
        actions.append(
            "Run  python main.py --mode train --train-iters 2  "
            "to create your first checkpoint."
        )

    # 4. Checkpoints exist but inference not yet verified
    if checkpoints_ready > 0:
        actions.append(
            "Run  python main.py --check-inference  "
            "to verify the model loads correctly for generation."
        )
        actions.append(
            "Run  python main.py --generate  or  python main.py --interactive  "
            "to generate text from your trained model."
        )

    # 5. Always include the dashboard reminder
    actions.append(
        "Use  python main.py --mode diagnostics  anytime to view this dashboard."
    )

    return actions


def print_recommended_next_actions(actions: list[str]) -> None:
    """Print a numbered list of recommended next actions."""
    if not actions:
        print_success("All tracked artifacts look ready.")
        return
    lines = "\n".join(f"  {i+1}. {a}" for i, a in enumerate(actions))
    print_info(f"Recommended Next Actions\n\n{lines}")


# ---------------------------------------------------------------------------
# Main dashboard orchestrator
# ---------------------------------------------------------------------------


def run_unified_dashboard() -> dict[str, Any]:
    """Run the read-only ForgeMind Studio control dashboard.

    Collects all statuses, prints the dashboard, and returns a summary dict.
    Does NOT train, validate, generate text, save files, or modify anything.

    Returns:
        dict: All collected statuses and summary data.
    """
    safe_print_step("validation", "🧭 ForgeMind Studio Control Dashboard")

    # Collect all statuses
    folder_statuses     = collect_folder_statuses()
    config_statuses     = collect_config_statuses()
    data_statuses       = collect_data_artifact_statuses()
    model_statuses      = collect_model_statuses()
    training_statuses   = collect_training_statuses()
    checkpoint_statuses = collect_checkpoint_statuses()
    log_statuses        = collect_log_statuses()
    inference_statuses  = collect_inference_statuses()
    command_statuses    = collect_command_statuses()

    # Build and print summary
    summary = build_dashboard_summary(
        config_statuses     = config_statuses,
        data_statuses       = data_statuses,
        checkpoint_statuses = checkpoint_statuses,
        log_statuses        = log_statuses,
    )
    print_dashboard_summary(summary)

    # Print all section tables
    print_status_table("Core Folders",                folder_statuses)
    print_status_table("Config Files",                config_statuses)
    print_status_table("Data and Tokenizer Artifacts", data_statuses)
    print_status_table("Model Modules",               model_statuses)
    print_status_table("Training Engine",             training_statuses)
    print_status_table("Checkpoints",                 checkpoint_statuses)
    print_status_table("Logs",                        log_statuses)
    print_status_table("Inference",                   inference_statuses)
    print_status_table("Available Commands",          command_statuses)

    # Recommended actions
    actions = get_recommended_next_actions(
        config_statuses     = config_statuses,
        data_statuses       = data_statuses,
        checkpoint_statuses = checkpoint_statuses,
        log_statuses        = log_statuses,
    )
    print_recommended_next_actions(actions)

    print_success("Dashboard scan completed. No files were modified.")
    print_warning(
        "Deep diagnostics, automatic repair, tests, and benchmarks "
        "are not implemented in Step 21. Use  python main.py --health-check  "
        "for deep health checks."
    )

    return {
        "summary":               asdict(summary),
        "folders":               [asdict(s) for s in folder_statuses],
        "configs":               [asdict(s) for s in config_statuses],
        "data":                  [asdict(s) for s in data_statuses],
        "model":                 [asdict(s) for s in model_statuses],
        "training":              [asdict(s) for s in training_statuses],
        "checkpoints":           [asdict(s) for s in checkpoint_statuses],
        "logs":                  [asdict(s) for s in log_statuses],
        "inference":             [asdict(s) for s in inference_statuses],
        "commands":              [asdict(s) for s in command_statuses],
        "recommended_next_actions": actions,
    }


# ---------------------------------------------------------------------------
# Module entry point
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# ── STEP 22: DEEP HEALTH CHECKS ───────────────────────────────────────────
# ---------------------------------------------------------------------------


@dataclass
class HealthCheckResult:
    """One deep health check result.

    Attributes:
        name:           Human-readable check name.
        status:         One of ``"pass"``, ``"fail"``, ``"warning"``, ``"skip"``.
        severity:       One of ``"info"``, ``"low"``, ``"medium"``, ``"high"``,
                        ``"critical"``.
        message:        Short explanation.
        recommendation: Optional safe action suggestion.
        path:           Relative path string, or ``None``.
        details:        Optional JSON-friendly dict of extra context.
    """

    name: str
    status: str
    severity: str
    message: str
    recommendation: str | None = None
    path: str | None = None
    details: dict[str, Any] | None = None


@dataclass
class HealthReport:
    """Top-level summary of all deep health check results.

    Attributes:
        project_name:      ``"ForgeMind Studio"``
        engine_name:       ``"NanoText-Core"``
        total_checks:      Total number of checks run.
        passed:            Checks with status ``"pass"``.
        warnings:          Checks with status ``"warning"``.
        failed:            Checks with status ``"fail"``.
        skipped:           Checks with status ``"skip"``.
        critical_failures: Checks with status ``"fail"`` and severity ``"critical"``.
        overall_status:    ``"healthy"``, ``"warning"``, ``"needs_attention"``,
                           or ``"critical"``.
    """

    project_name: str
    engine_name: str
    total_checks: int
    passed: int
    warnings: int
    failed: int
    skipped: int
    critical_failures: int
    overall_status: str


# ---------------------------------------------------------------------------
# Health check helpers
# ---------------------------------------------------------------------------

_VALID_STATUSES   = {"pass", "fail", "warning", "skip"}
_VALID_SEVERITIES = {"info", "low", "medium", "high", "critical"}

_HEALTH_STATUS_ICONS = {
    "pass":    "✅ pass",
    "fail":    "❌ fail",
    "warning": "⚠️  warning",
    "skip":    "⏭️  skip",
}
_SEVERITY_ICONS = {
    "critical": "🔥 critical",
    "high":     "🔴 high",
    "medium":   "🟠 medium",
    "low":      "🟡 low",
    "info":     "🔵 info",
}


def resolve_project_path(relative_path: str | Path) -> Path:
    """Resolve a relative path under the project root.

    Args:
        relative_path: A relative path string or ``Path``.

    Returns:
        Path: Resolved absolute path.

    Raises:
        ValidationError: If the path is absolute.
    """
    p = Path(relative_path)
    if p.is_absolute():
        raise ValidationError(
            f"Absolute paths are not allowed. Found: {p}\n"
            "Use a relative path."
        )
    return (PROJECT_ROOT / p).resolve()


def make_health_result(
    *,
    name: str,
    status: str,
    severity: str,
    message: str,
    recommendation: str | None = None,
    path: str | None = None,
    details: dict[str, Any] | None = None,
) -> HealthCheckResult:
    """Build a :class:`HealthCheckResult` with validated status and severity.

    Raises:
        ValidationError: If status or severity is not a recognised value.
    """
    if status not in _VALID_STATUSES:
        raise ValidationError(
            f"make_health_result: invalid status '{status}'. "
            f"Must be one of {sorted(_VALID_STATUSES)}."
        )
    if severity not in _VALID_SEVERITIES:
        raise ValidationError(
            f"make_health_result: invalid severity '{severity}'. "
            f"Must be one of {sorted(_VALID_SEVERITIES)}."
        )
    return HealthCheckResult(
        name           = name,
        status         = status,
        severity       = severity,
        message        = message,
        recommendation = recommendation,
        path           = path,
        details        = details,
    )


def load_json_strict_check(
    path: Path,
    *,
    name: str,
) -> tuple[dict[str, Any] | None, HealthCheckResult]:
    """Attempt to load a JSON file and return (data, health_result).

    Args:
        path: Absolute path to the JSON file.
        name: Human-readable name for error messages.

    Returns:
        tuple: ``(dict_or_None, HealthCheckResult)``
    """
    rel = make_relative_path(path)

    if not path.is_file():
        return None, make_health_result(
            name           = f"{name} — JSON load",
            status         = "fail",
            severity       = "high",
            message        = f"{name} not found.",
            recommendation = f"Restore or recreate {rel}.",
            path           = rel,
        )

    try:
        raw  = path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        return None, make_health_result(
            name           = f"{name} — JSON load",
            status         = "fail",
            severity       = "high",
            message        = f"{name} contains invalid JSON: {exc}.",
            recommendation = "Fix JSON syntax. Use a validator or VS Code JSON checker.",
            path           = rel,
        )
    except Exception as exc:  # noqa: BLE001
        return None, make_health_result(
            name           = f"{name} — JSON load",
            status         = "fail",
            severity       = "high",
            message        = f"Could not read {name}: {type(exc).__name__}: {exc}.",
            recommendation = f"Check file permissions for {rel}.",
            path           = rel,
        )

    if not isinstance(data, dict):
        return None, make_health_result(
            name           = f"{name} — JSON load",
            status         = "fail",
            severity       = "high",
            message        = f"{name} is valid JSON but not a JSON object (got {type(data).__name__}).",
            recommendation = f"Restore {rel} to a valid JSON object.",
            path           = rel,
        )

    return data, make_health_result(
        name    = f"{name} — JSON load",
        status  = "pass",
        severity = "info",
        message  = f"{name} loaded successfully.",
        path     = rel,
    )


def check_required_fields(
    *,
    config_name: str,
    config: dict[str, Any],
    required_fields: list[str],
) -> list[HealthCheckResult]:
    """Check that every required field exists in a config dictionary.

    Args:
        config_name:     Human-readable config name for messages.
        config:          Loaded config dictionary.
        required_fields: List of expected top-level keys.

    Returns:
        list[HealthCheckResult]: One result per field.
    """
    results: list[HealthCheckResult] = []
    for field in required_fields:
        if field in config:
            results.append(make_health_result(
                name     = f"{config_name}.{field}",
                status   = "pass",
                severity = "info",
                message  = f"Field '{field}' present.",
            ))
        else:
            results.append(make_health_result(
                name           = f"{config_name}.{field}",
                status         = "fail",
                severity       = "high",
                message        = f"Required field '{field}' is missing from {config_name}.",
                recommendation = f"Add '{field}' to config/{config_name.lower().replace(' ', '_')}.json.",
            ))
    return results


def main() -> int:
    """Entry point for  python -m src.diagnostics.

    Supports:
        python -m src.diagnostics                        run unified dashboard
        python -m src.diagnostics --dashboard            run unified dashboard
        python -m src.diagnostics --health               run deep health checks
        python -m src.diagnostics --repair-plan          show repair suggestions
        python -m src.diagnostics --export               export all reports
        python -m src.diagnostics --export --export-format json      JSON only
        python -m src.diagnostics --export --export-format markdown  MD only
        python -m src.diagnostics --export --export-format all       both

    Returns:
        int: 0 on success, 1 on error.
    """
    import argparse
    from src.errors import format_exception_message

    parser = argparse.ArgumentParser(
        prog="python -m src.diagnostics",
        description="ForgeMind Studio — Diagnostics",
    )
    parser.add_argument("--dashboard",    action="store_true",
                        help="run unified project control dashboard (default)")
    parser.add_argument("--health",       action="store_true",
                        help="run deep read-only health checks")
    parser.add_argument("--repair-plan",  action="store_true", dest="repair_plan",
                        help="show safe read-only repair suggestions")
    parser.add_argument("--export",       action="store_true",
                        help="export diagnostics reports to reports/diagnostics/")
    parser.add_argument("--export-format", dest="export_format",
                        choices=["json", "markdown", "all"], default="all",
                        help="export format: json, markdown, or all (default: all)")
    args = parser.parse_args()

    try:
        if args.health:
            run_deep_health_checks()
        elif args.repair_plan:
            run_safe_repair_plan()
        elif args.export:
            run_diagnostics_export(export_format=args.export_format)
        else:
            run_unified_dashboard()
        return 0
    except ValidationError as exc:
        print_error(format_exception_message(exc), tip="Fix the issue above and retry.")
        return 1
    except Exception as exc:  # noqa: BLE001
        print_error(format_exception_message(exc), tip="Run with --debug for the full traceback.")
        return 1


if __name__ == "__main__":  # final guard — must stay at very bottom
    raise SystemExit(main())  # moved to end of file after all definitions


def run_config_health_checks() -> tuple[dict[str, dict[str, Any]], list[HealthCheckResult]]:
    """Load and deeply check all four config JSON files.

    Returns:
        tuple: ``(loaded_configs_dict, health_results_list)``
    """
    configs: dict[str, dict[str, Any]] = {}
    results: list[HealthCheckResult]   = []

    specs = [
        ("data_config",   CONFIG_DIR / "data_config.json",   _DATA_CONFIG_FIELDS),
        ("model_config",  CONFIG_DIR / "model_config.json",  _MODEL_CONFIG_FIELDS),
        ("train_config",  CONFIG_DIR / "train_config.json",  _TRAIN_CONFIG_FIELDS),
        ("sample_config", CONFIG_DIR / "sample_config.json", _SAMPLE_CONFIG_FIELDS),
    ]

    for key, path, fields in specs:
        data, load_result = load_json_strict_check(path, name=key)
        results.append(load_result)
        if data is not None:
            configs[key] = data
            results.extend(check_required_fields(
                config_name     = key,
                config          = data,
                required_fields = fields,
            ))

    return configs, results


# ---------------------------------------------------------------------------
# Cross-config consistency checks
# ---------------------------------------------------------------------------


def run_cross_config_consistency_checks(
    configs: dict[str, dict[str, Any]]
) -> list[HealthCheckResult]:
    """Check consistency between the four loaded config dictionaries."""
    results: list[HealthCheckResult] = []
    dc = configs.get("data_config",   {})
    mc = configs.get("model_config",  {})
    tc = configs.get("train_config",  {})
    sc = configs.get("sample_config", {})

    # 1. vocab_size agreement: data vs model
    dv = dc.get("vocab_size")
    mv = mc.get("vocab_size")
    if dv is not None and mv is not None:
        if dv == mv:
            results.append(make_health_result(
                name="vocab_size consistency",
                status="pass", severity="info",
                message=f"data_config and model_config agree: vocab_size={dv}.",
            ))
        else:
            results.append(make_health_result(
                name="vocab_size consistency",
                status="fail", severity="high",
                message=f"Vocab size mismatch: data_config={dv}, model_config={mv}.",
                recommendation="Run python main.py --mode prepare-data then retrain.",
            ))

    # 2. tokenizer path: sample vs data
    dt = dc.get("tokenizer_path")
    st = sc.get("tokenizer_path")
    if dt and st and dt != st:
        results.append(make_health_result(
            name="tokenizer_path consistency",
            status="warning", severity="medium",
            message=f"sample_config.tokenizer_path={st!r} differs from data_config.tokenizer_path={dt!r}.",
            recommendation="Align tokenizer_path in sample_config.json with data_config.json.",
        ))
    elif dt and st:
        results.append(make_health_result(
            name="tokenizer_path consistency",
            status="pass", severity="info",
            message="sample_config and data_config agree on tokenizer_path.",
        ))

    # 3. sample checkpoint path vs train config paths
    sckpt = sc.get("checkpoint_path", "")
    known = {
        tc.get("latest_checkpoint_path", ""),
        tc.get("best_checkpoint_path",   ""),
        tc.get("latest_safetensors_path", ""),
        tc.get("best_safetensors_path",   ""),
    }
    known.discard("")
    if sckpt and known:
        if sckpt in known:
            results.append(make_health_result(
                name="sample checkpoint path",
                status="pass", severity="info",
                message="sample_config.checkpoint_path matches a known train_config path.",
            ))
        else:
            results.append(make_health_result(
                name="sample checkpoint path",
                status="warning", severity="low",
                message=(
                    f"sample_config.checkpoint_path={sckpt!r} does not match any "
                    "checkpoint path in train_config.json."
                ),
                recommendation="Update sample_config.checkpoint_path to checkpoints/latest.pt or checkpoints/best.pt.",
            ))

    # 4. n_embd % n_head
    ne = mc.get("n_embd")
    nh = mc.get("n_head")
    if ne and nh:
        if ne % nh == 0:
            results.append(make_health_result(
                name="n_embd % n_head",
                status="pass", severity="info",
                message=f"n_embd={ne} is divisible by n_head={nh} (head_dim={ne//nh}).",
            ))
        else:
            results.append(make_health_result(
                name="n_embd % n_head",
                status="fail", severity="critical",
                message=f"n_embd={ne} is NOT divisible by n_head={nh}. Model cannot be built.",
                recommendation="Fix model_config.json: n_embd must be divisible by n_head.",
            ))

    # 5. dropout range
    dr = mc.get("dropout")
    if dr is not None:
        try:
            dr_f = float(dr)
            if 0.0 <= dr_f < 1.0:
                results.append(make_health_result(
                    name="model dropout",
                    status="pass", severity="info",
                    message=f"dropout={dr_f} is in valid range [0, 1).",
                ))
            else:
                results.append(make_health_result(
                    name="model dropout",
                    status="fail", severity="high",
                    message=f"dropout={dr_f} is outside [0, 1).",
                    recommendation="Set dropout to a value in [0.0, 1.0) in model_config.json.",
                ))
        except (TypeError, ValueError):
            results.append(make_health_result(
                name="model dropout",
                status="fail", severity="high",
                message=f"model_config.dropout is not a valid number: {dr!r}.",
            ))

    # 6. train_ratio
    tr = dc.get("train_ratio")
    if tr is not None:
        try:
            tr_f = float(tr)
            if 0 < tr_f < 1:
                results.append(make_health_result(
                    name="train_ratio",
                    status="pass", severity="info",
                    message=f"train_ratio={tr_f} is valid.",
                ))
            else:
                results.append(make_health_result(
                    name="train_ratio",
                    status="fail", severity="high",
                    message=f"train_ratio={tr_f} is outside (0, 1).",
                    recommendation="Set train_ratio to a value between 0 and 1 in data_config.json.",
                ))
        except (TypeError, ValueError):
            results.append(make_health_result(
                name="train_ratio",
                status="fail", severity="high",
                message=f"data_config.train_ratio is not a valid number: {tr!r}.",
            ))

    # 7. Sampling value range checks
    temp = sc.get("temperature")
    if temp is not None:
        try:
            if float(temp) > 0:
                results.append(make_health_result(name="sample temperature", status="pass", severity="info", message=f"temperature={temp} is valid (> 0)."))
            else:
                results.append(make_health_result(name="sample temperature", status="fail", severity="high", message=f"temperature={temp} must be > 0.", recommendation="Fix temperature in sample_config.json."))
        except (TypeError, ValueError):
            results.append(make_health_result(name="sample temperature", status="fail", severity="high", message=f"temperature={temp!r} is not a valid number."))

    top_p = sc.get("top_p")
    if top_p is not None:
        try:
            if 0 < float(top_p) <= 1:
                results.append(make_health_result(name="sample top_p", status="pass", severity="info", message=f"top_p={top_p} is valid."))
            else:
                results.append(make_health_result(name="sample top_p", status="fail", severity="medium", message=f"top_p={top_p} must be in (0, 1].", recommendation="Fix top_p in sample_config.json."))
        except (TypeError, ValueError):
            results.append(make_health_result(name="sample top_p", status="fail", severity="medium", message=f"top_p={top_p!r} is not a valid number."))

    rp = sc.get("repetition_penalty")
    if rp is not None:
        try:
            if float(rp) > 0:
                results.append(make_health_result(name="repetition_penalty", status="pass", severity="info", message=f"repetition_penalty={rp} is valid."))
            else:
                results.append(make_health_result(name="repetition_penalty", status="warning", severity="medium", message=f"repetition_penalty={rp} must be > 0.", recommendation="Fix repetition_penalty in sample_config.json."))
        except (TypeError, ValueError):
            pass

    # 8. Path safety — important paths must not be absolute
    path_fields = [
        ("data_config",   "tokenizer_path",         dc.get("tokenizer_path")),
        ("data_config",   "train_bin_path",          dc.get("train_bin_path")),
        ("data_config",   "val_bin_path",            dc.get("val_bin_path")),
        ("data_config",   "metadata_path",           dc.get("metadata_path")),
        ("train_config",  "train_log_path",          tc.get("train_log_path")),
        ("train_config",  "latest_checkpoint_path",  tc.get("latest_checkpoint_path")),
        ("train_config",  "best_checkpoint_path",    tc.get("best_checkpoint_path")),
        ("sample_config", "checkpoint_path",         sc.get("checkpoint_path")),
        ("sample_config", "tokenizer_path",          sc.get("tokenizer_path")),
    ]
    for cfg_name, field_name, val in path_fields:
        if val is not None and isinstance(val, str) and Path(val).is_absolute():
            results.append(make_health_result(
                name=f"{cfg_name}.{field_name} absolute path",
                status="fail", severity="medium",
                message=f"{cfg_name}.{field_name}={val!r} is an absolute path. Only relative paths are allowed.",
                recommendation=f"Change to a relative path in config/{cfg_name}.json.",
            ))

    return results


# ---------------------------------------------------------------------------
# Tokenizer health checks
# ---------------------------------------------------------------------------


def run_tokenizer_health_checks(
    configs: dict[str, dict[str, Any]]
) -> list[HealthCheckResult]:
    """Load and health-check the tokenizer file."""
    results: list[HealthCheckResult] = []
    dc = configs.get("data_config", {})
    sc = configs.get("sample_config", {})

    tok_rel = dc.get("tokenizer_path") or sc.get("tokenizer_path") or "data/processed/tokenizer.json"
    tok_path = DATA_PROCESSED_DIR / "tokenizer.json"  # canonical default

    if not tok_path.is_file():
        results.append(make_health_result(
            name="tokenizer file",
            status="fail", severity="high",
            message=f"Tokenizer file not found: {make_relative_path(tok_path)}.",
            recommendation="Run python main.py --mode prepare-data.",
            path=make_relative_path(tok_path),
        ))
        return results

    size = tok_path.stat().st_size
    if size == 0:
        results.append(make_health_result(
            name="tokenizer file",
            status="fail", severity="high",
            message="Tokenizer file exists but is empty.",
            recommendation="Run python main.py --mode prepare-data to regenerate.",
            path=make_relative_path(tok_path),
        ))
        return results

    results.append(make_health_result(
        name="tokenizer file",
        status="pass", severity="info",
        message=f"Tokenizer file found ({size:,} bytes).",
        path=make_relative_path(tok_path),
    ))

    # Attempt to load tokenizer
    try:
        from src.tokenizer_io import load_tokenizer
        tokenizer = load_tokenizer(tok_path)
    except Exception as exc:  # noqa: BLE001
        results.append(make_health_result(
            name="tokenizer load",
            status="fail", severity="high",
            message=f"Failed to load tokenizer: {type(exc).__name__}: {exc}.",
            recommendation="Regenerate tokenizer: python main.py --mode prepare-data.",
            path=make_relative_path(tok_path),
        ))
        return results

    results.append(make_health_result(
        name="tokenizer load",
        status="pass", severity="info",
        message="Tokenizer loaded successfully.",
        path=make_relative_path(tok_path),
    ))

    # Check vocab size
    try:
        actual_vocab = tokenizer.get_vocab_size()
        expected_vocab = dc.get("vocab_size") or configs.get("model_config", {}).get("vocab_size")
        if expected_vocab and actual_vocab != int(expected_vocab):
            sev = "high" if abs(actual_vocab - int(expected_vocab)) > 100 else "medium"
            results.append(make_health_result(
                name="tokenizer vocab_size",
                status="warning", severity=sev,
                message=f"Tokenizer vocab_size={actual_vocab}, config expects {expected_vocab}.",
                recommendation="Run python main.py --mode prepare-data then retrain.",
            ))
        else:
            results.append(make_health_result(
                name="tokenizer vocab_size",
                status="pass", severity="info",
                message=f"Tokenizer vocab_size={actual_vocab}.",
            ))
    except Exception:  # noqa: BLE001
        pass

    # Check special tokens
    special_tokens_to_check = ["<pad>", "<unk>", "<bos>", "<eos>"]
    for tok in special_tokens_to_check:
        try:
            tid = tokenizer.token_to_id(tok)
            if tid is not None:
                results.append(make_health_result(
                    name=f"special token {tok}",
                    status="pass", severity="info",
                    message=f"Special token {tok!r} → id={tid}.",
                ))
            else:
                results.append(make_health_result(
                    name=f"special token {tok}",
                    status="warning", severity="low",
                    message=f"Special token {tok!r} not found in tokenizer vocabulary.",
                    recommendation="This may cause EOS stop to not work during generation.",
                ))
        except Exception:  # noqa: BLE001
            pass

    # Tiny smoke test: encode → decode
    try:
        from src.tokenizer_io import encode_text
        ids = encode_text(tokenizer, "Hello world")
        if not ids:
            results.append(make_health_result(
                name="tokenizer encode smoke test",
                status="fail", severity="medium",
                message="Encoding 'Hello world' produced empty token list.",
            ))
        else:
            decoded = tokenizer.decode(ids)
            results.append(make_health_result(
                name="tokenizer encode/decode smoke test",
                status="pass", severity="info",
                message=f"Encoded 'Hello world' → {len(ids)} tokens → decoded OK.",
                details={"token_ids": ids[:10]},
            ))
    except Exception as exc:  # noqa: BLE001
        results.append(make_health_result(
            name="tokenizer encode/decode smoke test",
            status="warning", severity="medium",
            message=f"Tokenizer encode/decode smoke test failed: {type(exc).__name__}: {exc}.",
        ))

    return results


# ---------------------------------------------------------------------------
# Shard metadata + binary shard health checks
# ---------------------------------------------------------------------------


def run_shard_metadata_health_checks(
    configs: dict[str, dict[str, Any]]
) -> tuple[dict[str, Any] | None, list[HealthCheckResult]]:
    """Load and check shard metadata consistency."""
    results: list[HealthCheckResult] = []
    mc = configs.get("model_config", {})

    meta_path = DATA_SHARDS_DIR / "meta.json"
    meta_data, load_result = load_json_strict_check(meta_path, name="shard meta.json")
    results.append(load_result)

    if meta_data is None:
        return None, results

    required = ["vocab_size","block_size","train_tokens","val_tokens",
                "total_tokens","dtype","train_bin_path","val_bin_path","tokenizer_path"]
    for field in required:
        if field in meta_data:
            results.append(make_health_result(
                name=f"meta.{field}", status="pass", severity="info",
                message=f"meta.json field '{field}' present.",
            ))
        else:
            results.append(make_health_result(
                name=f"meta.{field}", status="fail", severity="high",
                message=f"meta.json missing required field '{field}'.",
                recommendation="Regenerate shards: python main.py --mode prepare-data.",
            ))

    # Compare vocab size
    mv = mc.get("vocab_size")
    sv = meta_data.get("vocab_size")
    if mv and sv and int(mv) != int(sv):
        results.append(make_health_result(
            name="shard/model vocab_size",
            status="fail", severity="high",
            message=f"Shard vocab_size={sv} != model_config vocab_size={mv}.",
            recommendation="Run python main.py --mode prepare-data then retrain.",
        ))
    elif mv and sv:
        results.append(make_health_result(
            name="shard/model vocab_size",
            status="pass", severity="info",
            message=f"Shard and model vocab_size agree: {sv}.",
        ))

    # Compare block size
    mb = mc.get("block_size")
    sb = meta_data.get("block_size")
    if mb and sb:
        if int(sb) >= int(mb):
            results.append(make_health_result(
                name="shard/model block_size",
                status="pass", severity="info",
                message=f"Shard block_size={sb} >= model block_size={mb}. OK.",
            ))
        else:
            results.append(make_health_result(
                name="shard/model block_size",
                status="fail", severity="high",
                message=f"Shard block_size={sb} < model block_size={mb}. Shards are too short.",
                recommendation="Regenerate shards with larger block_size or reduce model block_size.",
            ))

    # Check token counts
    train_t = meta_data.get("train_tokens", 0)
    val_t   = meta_data.get("val_tokens",   0)
    total_t = meta_data.get("total_tokens", 0)
    blk     = meta_data.get("block_size",   1)
    if train_t and val_t and total_t:
        if int(train_t) + int(val_t) == int(total_t):
            results.append(make_health_result(
                name="shard token counts",
                status="pass", severity="info",
                message=f"train={train_t:,} + val={val_t:,} = total={total_t:,}.",
            ))
        else:
            results.append(make_health_result(
                name="shard token counts",
                status="fail", severity="medium",
                message=f"train({train_t}) + val({val_t}) != total({total_t}). Metadata inconsistent.",
                recommendation="Regenerate shards: python main.py --mode prepare-data.",
            ))
        if int(train_t) <= int(blk):
            results.append(make_health_result(
                name="train_tokens > block_size",
                status="fail", severity="high",
                message=f"train_tokens={train_t} is not greater than block_size={blk}.",
                recommendation="Add more training data and re-run prepare-data.",
            ))

    # dtype check
    dtype_str = meta_data.get("dtype", "")
    if dtype_str in ("uint16", "uint32"):
        results.append(make_health_result(
            name="shard dtype",
            status="pass", severity="info",
            message=f"dtype={dtype_str} is valid.",
        ))
    elif dtype_str:
        results.append(make_health_result(
            name="shard dtype",
            status="fail", severity="high",
            message=f"dtype={dtype_str!r} is not uint16 or uint32.",
            recommendation="Regenerate shards: python main.py --mode prepare-data.",
        ))

    return meta_data, results


def run_binary_shard_health_checks(
    *,
    configs: dict[str, dict[str, Any]],
    metadata: dict[str, Any] | None,
) -> list[HealthCheckResult]:
    """Read-only binary shard consistency checks using NumPy memmap."""
    results: list[HealthCheckResult] = []

    if np is None:
        results.append(make_health_result(
            name="binary shard checks",
            status="skip", severity="info",
            message="NumPy is not installed. Binary shard checks skipped.",
            recommendation="Install: pip install -r requirements.txt",
        ))
        return results

    mc        = configs.get("model_config", {})
    vocab_size = int(mc.get("vocab_size", 0)) if mc.get("vocab_size") else 0
    dtype_str  = metadata.get("dtype", "uint16") if metadata else "uint16"
    np_dtype   = np.uint16 if dtype_str == "uint16" else np.uint32
    item_size  = np.dtype(np_dtype).itemsize

    for split, path, expected_tokens_key in [
        ("train", DATA_SHARDS_DIR / "train.bin", "train_tokens"),
        ("val",   DATA_SHARDS_DIR / "val.bin",   "val_tokens"),
    ]:
        rel = make_relative_path(path)

        if not path.is_file():
            results.append(make_health_result(
                name=f"{split}.bin existence",
                status="fail", severity="high",
                message=f"{split}.bin not found.",
                recommendation="Run python main.py --mode prepare-data.",
                path=rel,
            ))
            continue

        size_bytes = path.stat().st_size
        if size_bytes == 0:
            results.append(make_health_result(
                name=f"{split}.bin not empty",
                status="fail", severity="high",
                message=f"{split}.bin is empty.",
                recommendation="Regenerate shards: python main.py --mode prepare-data.",
                path=rel,
            ))
            continue

        if size_bytes % item_size != 0:
            results.append(make_health_result(
                name=f"{split}.bin size divisibility",
                status="fail", severity="medium",
                message=f"{split}.bin size ({size_bytes}) is not divisible by dtype item size ({item_size}).",
                recommendation="Regenerate shards: python main.py --mode prepare-data.",
                path=rel,
            ))
            continue

        actual_tokens = size_bytes // item_size
        results.append(make_health_result(
            name=f"{split}.bin size",
            status="pass", severity="info",
            message=f"{split}.bin: {actual_tokens:,} tokens ({size_bytes:,} bytes).",
            path=rel,
        ))

        # Compare with metadata
        if metadata:
            expected_tokens = int(metadata.get(expected_tokens_key, 0))
            if expected_tokens and actual_tokens != expected_tokens:
                results.append(make_health_result(
                    name=f"{split}.bin token count vs metadata",
                    status="fail", severity="high",
                    message=(f"{split}.bin has {actual_tokens:,} tokens but meta.json says {expected_tokens:,}."),
                    recommendation="Regenerate shards: python main.py --mode prepare-data.",
                    path=rel,
                ))
            elif expected_tokens:
                results.append(make_health_result(
                    name=f"{split}.bin token count vs metadata",
                    status="pass", severity="info",
                    message=f"{split}.bin token count matches metadata ({actual_tokens:,}).",
                    path=rel,
                ))

        # Tiny memmap read
        try:
            data = np.memmap(path, dtype=np_dtype, mode="r")
            sample = data[:min(10, len(data))].tolist()
            del data  # release memmap

            if vocab_size > 0:
                if min(sample) < 0:
                    results.append(make_health_result(
                        name=f"{split}.bin token IDs negative",
                        status="fail", severity="high",
                        message=f"{split}.bin contains negative token IDs.",
                        path=rel,
                    ))
                elif max(sample) >= vocab_size:
                    results.append(make_health_result(
                        name=f"{split}.bin token IDs range",
                        status="fail", severity="high",
                        message=f"{split}.bin contains token IDs >= vocab_size ({vocab_size}).",
                        recommendation="Tokenizer and model vocab_size mismatch. Regenerate data.",
                        path=rel,
                    ))
                else:
                    results.append(make_health_result(
                        name=f"{split}.bin token IDs range",
                        status="pass", severity="info",
                        message=f"{split}.bin first {len(sample)} IDs are in range [0, {vocab_size}).",
                        path=rel,
                    ))
        except Exception as exc:  # noqa: BLE001
            results.append(make_health_result(
                name=f"{split}.bin memmap read",
                status="fail", severity="medium",
                message=f"Could not read {split}.bin as memmap: {type(exc).__name__}: {exc}.",
                recommendation="Regenerate shards: python main.py --mode prepare-data.",
                path=rel,
            ))

    return results


# ---------------------------------------------------------------------------
# Checkpoint payload health checks
# ---------------------------------------------------------------------------


def run_checkpoint_payload_health_checks(
    configs: dict[str, dict[str, Any]]
) -> list[HealthCheckResult]:
    """Load and inspect .pt checkpoint payload structures (read-only)."""
    results: list[HealthCheckResult] = []

    if torch is None:
        results.append(make_health_result(
            name="checkpoint payload checks",
            status="skip", severity="info",
            message="PyTorch is not installed. Checkpoint payload checks skipped.",
            recommendation="Install: pip install -r requirements.txt",
        ))
        return results

    tc = configs.get("train_config", {})
    mc = configs.get("model_config", {})

    checkpoints_to_check = [
        ("latest.pt", tc.get("latest_checkpoint_path", "checkpoints/latest.pt")),
        ("best.pt",   tc.get("best_checkpoint_path",   "checkpoints/best.pt")),
    ]
    required_payload_fields = [
        "checkpoint_version", "iteration", "next_iteration",
        "model_state_dict", "optimizer_state_dict",
        "train_config", "model_config", "tokens_seen",
    ]

    for label, rel_path in checkpoints_to_check:
        try:
            ckpt_path = resolve_project_path(rel_path)
        except ValidationError:
            ckpt_path = CHECKPOINT_DIR / label

        if not ckpt_path.is_file():
            results.append(make_health_result(
                name=f"{label} existence",
                status="warning", severity="low",
                message=f"{label} not found. Train first.",
                recommendation="Run python main.py --mode train --train-iters 2.",
                path=make_relative_path(ckpt_path),
            ))
            continue

        try:
            payload = torch.load(ckpt_path, map_location="cpu")
        except Exception as exc:  # noqa: BLE001
            results.append(make_health_result(
                name=f"{label} load",
                status="fail", severity="high",
                message=f"Failed to load {label}: {type(exc).__name__}: {exc}.",
                recommendation="Checkpoint may be corrupt. Retrain to create a fresh checkpoint.",
                path=make_relative_path(ckpt_path),
            ))
            continue

        if not isinstance(payload, dict):
            results.append(make_health_result(
                name=f"{label} payload type",
                status="fail", severity="high",
                message=f"{label} payload is not a dict (got {type(payload).__name__}).",
                path=make_relative_path(ckpt_path),
            ))
            continue

        results.append(make_health_result(
            name=f"{label} load",
            status="pass", severity="info",
            message=f"{label} loaded successfully.",
            path=make_relative_path(ckpt_path),
        ))

        # Required field checks
        for field in required_payload_fields:
            if field in payload:
                results.append(make_health_result(
                    name=f"{label}.{field}", status="pass", severity="info",
                    message=f"Field '{field}' present.",
                ))
            else:
                results.append(make_health_result(
                    name=f"{label}.{field}", status="fail", severity="high",
                    message=f"Required field '{field}' missing from {label}.",
                    recommendation="Checkpoint may be from an older or incompatible version.",
                ))

        # next_iteration == iteration + 1
        it  = payload.get("iteration", -1)
        nxt = payload.get("next_iteration", -1)
        if isinstance(it, int) and isinstance(nxt, int):
            if nxt == it + 1:
                results.append(make_health_result(
                    name=f"{label} iteration consistency",
                    status="pass", severity="info",
                    message=f"iteration={it}, next_iteration={nxt} (consistent).",
                ))
            else:
                results.append(make_health_result(
                    name=f"{label} iteration consistency",
                    status="fail", severity="medium",
                    message=f"next_iteration={nxt} != iteration+1={it+1}.",
                ))

        # tokens_seen >= 0
        ts = payload.get("tokens_seen", -1)
        if isinstance(ts, int) and ts >= 0:
            results.append(make_health_result(
                name=f"{label}.tokens_seen",
                status="pass", severity="info",
                message=f"tokens_seen={ts:,}.",
            ))

        # model_state_dict non-empty
        msd = payload.get("model_state_dict", {})
        if isinstance(msd, dict) and msd:
            results.append(make_health_result(
                name=f"{label} model_state_dict",
                status="pass", severity="info",
                message=f"model_state_dict has {len(msd)} keys.",
            ))
        else:
            results.append(make_health_result(
                name=f"{label} model_state_dict",
                status="fail", severity="critical",
                message="model_state_dict is empty or missing.",
                recommendation="Retrain: python main.py --mode train --train-iters 2.",
            ))

        # Compare checkpoint model config with current model config
        ckpt_mc = payload.get("model_config", {})
        if isinstance(ckpt_mc, dict) and mc:
            for key in ("vocab_size", "block_size", "n_layer", "n_head", "n_embd"):
                ckpt_val = ckpt_mc.get(key)
                curr_val = mc.get(key)
                if ckpt_val is not None and curr_val is not None and str(ckpt_val) != str(curr_val):
                    results.append(make_health_result(
                        name=f"{label} vs model_config.{key}",
                        status="warning", severity="high",
                        message=(
                            f"{label} was saved with {key}={ckpt_val} but "
                            f"current model_config.json has {key}={curr_val}. "
                            "Inference and resume may fail."
                        ),
                        recommendation="Restore the model_config.json used during training, or retrain.",
                    ))

    # Optional safetensors
    for label, field in [
        ("latest.safetensors", tc.get("latest_safetensors_path", "checkpoints/latest.safetensors")),
        ("best.safetensors",   tc.get("best_safetensors_path",   "checkpoints/best.safetensors")),
    ]:
        try:
            st_path = resolve_project_path(field)
        except ValidationError:
            st_path = CHECKPOINT_DIR / label
        if st_path.is_file():
            results.append(make_health_result(
                name=f"{label} (optional)",
                status="pass", severity="info",
                message=f"{label} found ({st_path.stat().st_size:,} bytes).",
                path=make_relative_path(st_path),
            ))
        else:
            results.append(make_health_result(
                name=f"{label} (optional)",
                status="warning", severity="low",
                message=f"{label} not found (optional model-only export).",
                path=make_relative_path(st_path),
            ))

    return results


# ---------------------------------------------------------------------------
# Training log health checks
# ---------------------------------------------------------------------------


def run_training_log_health_checks(
    configs: dict[str, dict[str, Any]]
) -> list[HealthCheckResult]:
    """Check training log JSONL readability and record composition."""
    results: list[HealthCheckResult] = []
    tc = configs.get("train_config", {})

    log_rel  = tc.get("train_log_path", "logs/train_log.jsonl")
    try:
        log_path = resolve_project_path(log_rel)
    except ValidationError:
        log_path = LOG_DIR / "train_log.jsonl"

    if not log_path.is_file():
        results.append(make_health_result(
            name="training log",
            status="warning", severity="low",
            message="Training log not found. It appears after training starts.",
            recommendation="Run python main.py --mode train --train-iters 2.",
            path=make_relative_path(log_path),
        ))
        return results

    results.append(make_health_result(
        name="training log",
        status="pass", severity="info",
        message=f"Training log found ({log_path.stat().st_size:,} bytes).",
        path=make_relative_path(log_path),
    ))

    train_recs = val_recs = ckpt_recs = invalid_lines = parsed = 0
    try:
        with log_path.open("r", encoding="utf-8") as fh:
            for lineno, raw_line in enumerate(fh, 1):
                if lineno > 400:  # read at most 400 lines
                    break
                line = raw_line.strip()
                if not line:
                    continue
                parsed += 1
                try:
                    record = json.loads(line)
                    rtype = record.get("type", "")
                    if rtype == "train":
                        train_recs += 1
                    elif rtype == "validation":
                        val_recs += 1
                    elif rtype == "checkpoint":
                        ckpt_recs += 1
                except json.JSONDecodeError:
                    invalid_lines += 1
    except Exception as exc:  # noqa: BLE001
        results.append(make_health_result(
            name="training log readability",
            status="fail", severity="medium",
            message=f"Could not read training log: {type(exc).__name__}: {exc}.",
            path=make_relative_path(log_path),
        ))
        return results

    details = {
        "parsed_lines": parsed,
        "invalid_lines": invalid_lines,
        "train_records": train_recs,
        "validation_records": val_recs,
        "checkpoint_records": ckpt_recs,
    }

    if invalid_lines > 5:
        results.append(make_health_result(
            name="training log JSONL validity",
            status="fail", severity="medium",
            message=f"Training log has {invalid_lines} invalid JSONL lines out of {parsed} parsed.",
            recommendation="Do not manually edit logs/train_log.jsonl.",
            details=details,
        ))
    elif invalid_lines > 0:
        results.append(make_health_result(
            name="training log JSONL validity",
            status="warning", severity="low",
            message=f"Training log has {invalid_lines} invalid lines (minor).",
            details=details,
        ))
    else:
        results.append(make_health_result(
            name="training log JSONL validity",
            status="pass", severity="info",
            message=f"All {parsed} parsed lines are valid JSONL.",
            details=details,
        ))

    if train_recs == 0:
        results.append(make_health_result(
            name="training log: train records",
            status="warning", severity="low",
            message="No 'train' type records found in the first 400 log lines.",
        ))
    else:
        results.append(make_health_result(
            name="training log: train records",
            status="pass", severity="info",
            message=f"Found {train_recs} 'train' records.",
        ))

    if val_recs == 0:
        results.append(make_health_result(
            name="training log: validation records",
            status="warning", severity="low",
            message="No 'validation' type records found. Training may not have run validation yet.",
        ))

    if ckpt_recs == 0:
        results.append(make_health_result(
            name="training log: checkpoint records",
            status="warning", severity="low",
            message="No 'checkpoint' type records found.",
        ))

    return results


# ---------------------------------------------------------------------------
# Inference readiness health checks
# ---------------------------------------------------------------------------


def run_inference_readiness_health_checks(
    configs: dict[str, dict[str, Any]]
) -> list[HealthCheckResult]:
    """Shallow inference readiness check without generating text."""
    results: list[HealthCheckResult] = []
    sc = configs.get("sample_config", {})

    if not sc:
        results.append(make_health_result(
            name="inference readiness",
            status="skip", severity="info",
            message="sample_config.json not loaded — inference checks skipped.",
        ))
        return results

    # Checkpoint path
    ckpt_rel = sc.get("checkpoint_path", "")
    if ckpt_rel:
        try:
            ckpt_path = resolve_project_path(ckpt_rel)
            if ckpt_path.is_file():
                results.append(make_health_result(
                    name="inference checkpoint path",
                    status="pass", severity="info",
                    message=f"Checkpoint exists: {ckpt_rel}.",
                    path=ckpt_rel,
                ))
            else:
                results.append(make_health_result(
                    name="inference checkpoint path",
                    status="fail", severity="high",
                    message=f"Checkpoint not found: {ckpt_rel}.",
                    recommendation="Run python main.py --mode train --train-iters 2 first.",
                    path=ckpt_rel,
                ))
        except ValidationError:
            results.append(make_health_result(
                name="inference checkpoint path",
                status="fail", severity="medium",
                message=f"checkpoint_path={ckpt_rel!r} is an absolute path.",
                recommendation="Use a relative path in sample_config.json.",
            ))

    # Tokenizer path
    tok_rel = sc.get("tokenizer_path", "")
    if tok_rel:
        try:
            tok_path = resolve_project_path(tok_rel)
            if tok_path.is_file():
                results.append(make_health_result(
                    name="inference tokenizer path",
                    status="pass", severity="info",
                    message=f"Tokenizer exists: {tok_rel}.",
                    path=tok_rel,
                ))
            else:
                results.append(make_health_result(
                    name="inference tokenizer path",
                    status="fail", severity="high",
                    message=f"Tokenizer not found: {tok_rel}.",
                    recommendation="Run python main.py --mode prepare-data.",
                    path=tok_rel,
                ))
        except ValidationError:
            results.append(make_health_result(
                name="inference tokenizer path",
                status="fail", severity="medium",
                message=f"tokenizer_path={tok_rel!r} is an absolute path.",
            ))

    # Prompt
    prompt = sc.get("prompt", "")
    if prompt and prompt.strip():
        results.append(make_health_result(
            name="inference prompt", status="pass", severity="info",
            message=f"Prompt is non-empty ({len(prompt)} characters).",
        ))
    else:
        results.append(make_health_result(
            name="inference prompt", status="fail", severity="medium",
            message="sample_config.prompt is empty.",
            recommendation="Set a non-empty prompt in config/sample_config.json.",
        ))

    # max_new_tokens
    mnt = sc.get("max_new_tokens", 0)
    if isinstance(mnt, int) and mnt > 0:
        results.append(make_health_result(
            name="inference max_new_tokens", status="pass", severity="info",
            message=f"max_new_tokens={mnt}.",
        ))
    else:
        results.append(make_health_result(
            name="inference max_new_tokens", status="fail", severity="medium",
            message=f"max_new_tokens={mnt!r} must be a positive integer.",
            recommendation="Fix max_new_tokens in sample_config.json.",
        ))

    # stream_output and typewriter_delay
    for field, ftype in [("stream_output", bool), ("interactive_mode", bool)]:
        val = sc.get(field)
        if isinstance(val, ftype):
            results.append(make_health_result(
                name=f"inference {field}", status="pass", severity="info",
                message=f"{field}={val}.",
            ))
        else:
            results.append(make_health_result(
                name=f"inference {field}", status="warning", severity="low",
                message=f"{field}={val!r} should be a bool.",
            ))

    tds = sc.get("typewriter_delay_seconds", -1)
    try:
        if float(tds) >= 0:
            results.append(make_health_result(
                name="inference typewriter_delay_seconds", status="pass", severity="info",
                message=f"typewriter_delay_seconds={tds}.",
            ))
        else:
            results.append(make_health_result(
                name="inference typewriter_delay_seconds", status="warning", severity="low",
                message=f"typewriter_delay_seconds={tds} should be >= 0.",
            ))
    except (TypeError, ValueError):
        pass

    return results


# ---------------------------------------------------------------------------
# Health report builder and printers
# ---------------------------------------------------------------------------


def build_health_report(results: list[HealthCheckResult]) -> HealthReport:
    """Compute the HealthReport summary from all results."""
    passed   = sum(1 for r in results if r.status == "pass")
    warnings = sum(1 for r in results if r.status == "warning")
    failed   = sum(1 for r in results if r.status == "fail")
    skipped  = sum(1 for r in results if r.status == "skip")
    critical = sum(1 for r in results if r.status == "fail" and r.severity == "critical")

    if critical > 0:
        overall = "critical"
    elif failed > 0:
        overall = "needs_attention"
    elif warnings > 0:
        overall = "warning"
    else:
        overall = "healthy"

    return HealthReport(
        project_name      = "ForgeMind Studio",
        engine_name       = "NanoText-Core",
        total_checks      = len(results),
        passed            = passed,
        warnings          = warnings,
        failed            = failed,
        skipped           = skipped,
        critical_failures = critical,
        overall_status    = overall,
    )


def print_health_results_table(
    title: str,
    results: list[HealthCheckResult],
) -> None:
    """Print a clean table of health check results."""
    rows: dict[str, str] = {}
    for r in results:
        status_icon   = _HEALTH_STATUS_ICONS.get(r.status, r.status)
        severity_icon = _SEVERITY_ICONS.get(r.severity, r.severity)
        line = f"{status_icon} [{severity_icon}] — {r.message}"
        if r.path:
            line += f"  [{r.path}]"
        if r.recommendation:
            line += f"  → {r.recommendation}"
        rows[r.name] = line
    print_config_table(title, rows)


def print_health_report_summary(report: HealthReport) -> None:
    """Print the top-level health report summary table."""
    overall_icons = {
        "healthy":          "🟢 healthy",
        "warning":          "🟡 warning",
        "needs_attention":  "🟠 needs attention",
        "critical":         "🔴 critical",
    }
    overall_icon = overall_icons.get(report.overall_status, report.overall_status)
    print_config_table(
        "Deep Health Report",
        {
            "Project":           report.project_name,
            "Engine":            report.engine_name,
            "Total Checks":      report.total_checks,
            "Passed":            report.passed,
            "Warnings":          report.warnings,
            "Failed":            report.failed,
            "Skipped":           report.skipped,
            "Critical Failures": report.critical_failures,
            "Overall Status":    overall_icon,
        },
    )


def get_health_next_actions(results: list[HealthCheckResult]) -> list[str]:
    """Generate safe recommended actions based on health check failures/warnings."""
    actions: list[str] = []
    msgs = " ".join(r.message for r in results if r.status in ("fail", "warning"))

    if any(r.status == "fail" and "config" in r.name.lower() for r in results):
        actions.append("Restore or fix failing config files. Check JSON syntax and required fields.")

    if any(r.status == "fail" and ("tokenizer" in r.name or "shard" in r.name or "train.bin" in r.name) for r in results):
        actions.append("Run  python main.py --mode prepare-data  to regenerate the tokenizer and shards.")

    if any(r.status == "fail" and "checkpoint" in r.name.lower() and "model_state" in r.name for r in results):
        actions.append("Retrain: python main.py --mode train --train-iters 2  (checkpoint may be corrupt).")

    if any("model_config" in r.name and r.status == "warning" for r in results if "vs" in r.name):
        actions.append("Restore the model_config.json used during training, or retrain from scratch.")

    if any(r.status in ("fail", "warning") and "inference" in r.name.lower() for r in results):
        actions.append("Run  python main.py --check-inference  to validate inference readiness.")

    warnings_only = all(r.status != "fail" for r in results if r.status in ("fail", "warning"))
    if warnings_only and any(r.status == "warning" for r in results):
        actions.append("Review warnings above before starting a long training run.")

    if all(r.status in ("pass", "skip") for r in results):
        actions.append("Project looks healthy! Run  python main.py --generate  or  python main.py --interactive.")

    actions.append("Use  python main.py --mode diagnostics  anytime to view the dashboard.")
    return actions


# ---------------------------------------------------------------------------
# Deep health checks orchestrator
# ---------------------------------------------------------------------------


def run_deep_health_checks() -> dict[str, Any]:
    """Run all deep read-only health checks and return a summary.

    Read-only: does NOT train, validate, generate text, save files, or
    modify anything.

    Returns:
        dict: report, results by section, next_actions.
    """
    safe_print_step("validation", "🧪 ForgeMind Studio Deep Health Checks")

    all_results: list[HealthCheckResult] = []

    # 1. Config health
    configs, config_results = run_config_health_checks()
    all_results.extend(config_results)

    # 2. Cross-config consistency
    cross_results = run_cross_config_consistency_checks(configs)
    all_results.extend(cross_results)

    # 3. Tokenizer
    tok_results = run_tokenizer_health_checks(configs)
    all_results.extend(tok_results)

    # 4. Shard metadata
    metadata, meta_results = run_shard_metadata_health_checks(configs)
    all_results.extend(meta_results)

    # 5. Binary shards
    bin_results = run_binary_shard_health_checks(configs=configs, metadata=metadata)
    all_results.extend(bin_results)

    # 6. Checkpoint payload
    ckpt_results = run_checkpoint_payload_health_checks(configs)
    all_results.extend(ckpt_results)

    # 7. Training log
    log_results = run_training_log_health_checks(configs)
    all_results.extend(log_results)

    # 8. Inference readiness
    inf_results = run_inference_readiness_health_checks(configs)
    all_results.extend(inf_results)

    # Report
    report = build_health_report(all_results)
    print_health_report_summary(report)

    # Tables
    print_health_results_table("Config Health",            config_results)
    print_health_results_table("Cross-Config Consistency", cross_results)
    print_health_results_table("Tokenizer Health",         tok_results)
    print_health_results_table("Shard Metadata Health",    meta_results)
    print_health_results_table("Binary Shard Health",      bin_results)
    print_health_results_table("Checkpoint Payload Health", ckpt_results)
    print_health_results_table("Training Log Health",      log_results)
    print_health_results_table("Inference Readiness",      inf_results)

    actions = get_health_next_actions(all_results)
    if actions:
        lines = "\n".join(f"  {i+1}. {a}" for i, a in enumerate(actions))
        print_info(f"Recommended Safe Actions\n\n{lines}")

    if report.failed == 0:
        print_success("Deep health checks completed. No files were modified.")
    else:
        print_warning(
            f"Deep health checks found {report.failed} failure(s) and "
            f"{report.warnings} warning(s). See tables above."
        )
    print_warning(
        "Automatic repair, test runner, benchmarks, and VRAM estimation "
        "are not implemented in Step 22."
    )

    return {
        "report":       asdict(report),
        "results":      [asdict(r) for r in all_results],
        "next_actions": actions,
    }


# ---------------------------------------------------------------------------
# ── STEP 23: SAFE REPAIR SUGGESTIONS ──────────────────────────────────────
# ---------------------------------------------------------------------------


_VALID_CATEGORIES  = {"config","data","tokenizer","shards","checkpoint","training_log",
                       "inference","dependency","workflow","unknown"}
_VALID_RISK_LEVELS = {"low", "medium", "high"}


@dataclass
class RepairSuggestion:
    """One safe repair suggestion derived from a health check failure/warning.

    Attributes:
        title:               Short human-readable title.
        category:            Topic area — e.g. ``"config"``, ``"shards"``.
        priority:            Lower = higher priority (1 is most urgent).
        severity:            Matches the source health check severity.
        issue:               What is wrong (the problem statement).
        why_it_matters:      Practical consequence of leaving it unfixed.
        recommended_command: Safe command to run (text only, not executed).
        manual_steps:        Step-by-step manual instructions.
        prerequisites:       Things that must be in place before the fix.
        risk_level:          ``"low"``, ``"medium"``, or ``"high"``.
        safety_note:         Caution note about applying the fix.
        related_check:       Name of the source HealthCheckResult.
        path:                Relative path string, if relevant.
    """

    title: str
    category: str
    priority: int
    severity: str
    issue: str
    why_it_matters: str
    recommended_command: str | None = None
    manual_steps: list[str] | None = None
    prerequisites: list[str] | None = None
    risk_level: str = "low"
    safety_note: str | None = None
    related_check: str | None = None
    path: str | None = None


@dataclass
class RepairPlan:
    """Top-level summary of all repair suggestions.

    Attributes:
        project_name:         ``"ForgeMind Studio"``
        engine_name:          ``"NanoText-Core"``
        total_suggestions:    Total number of suggestions generated.
        critical:             Suggestions with severity ``"critical"``.
        high:                 Suggestions with severity ``"high"``.
        medium:               Suggestions with severity ``"medium"``.
        low:                  Suggestions with severity ``"low"``.
        info:                 Suggestions with severity ``"info"``.
        highest_priority:     Lowest priority number (most urgent), or ``None``.
        overall_repair_status: ``"no_action_needed"``, ``"review_recommended"``,
                               ``"repair_recommended"``, or ``"urgent_repair_needed"``.
    """

    project_name: str
    engine_name: str
    total_suggestions: int
    critical: int
    high: int
    medium: int
    low: int
    info: int
    highest_priority: int | None
    overall_repair_status: str


# ---------------------------------------------------------------------------
# Repair suggestion helpers
# ---------------------------------------------------------------------------


def make_repair_suggestion(
    *,
    title: str,
    category: str,
    priority: int,
    severity: str,
    issue: str,
    why_it_matters: str,
    recommended_command: str | None = None,
    manual_steps: list[str] | None = None,
    prerequisites: list[str] | None = None,
    risk_level: str = "low",
    safety_note: str | None = None,
    related_check: str | None = None,
    path: str | None = None,
) -> RepairSuggestion:
    """Create a validated :class:`RepairSuggestion`."""
    if category not in _VALID_CATEGORIES:
        category = "unknown"
    if severity not in _VALID_SEVERITIES:
        severity = "medium"
    if risk_level not in _VALID_RISK_LEVELS:
        risk_level = "medium"
    if not isinstance(priority, int) or priority < 1:
        priority = 50
    return RepairSuggestion(
        title               = title,
        category            = category,
        priority            = priority,
        severity            = severity,
        issue               = issue,
        why_it_matters      = why_it_matters,
        recommended_command = recommended_command,
        manual_steps        = manual_steps or [],
        prerequisites       = prerequisites or [],
        risk_level          = risk_level,
        safety_note         = safety_note,
        related_check       = related_check,
        path                = path,
    )


def classify_health_result_category(result: HealthCheckResult) -> str:
    """Classify a health result into a repair category."""
    combined = ((result.name or "") + " " + (result.message or "") + " " +
                (result.path or "")).lower()

    if any(k in combined for k in ("config/", "config", "_config", "train_config",
                                    "model_config", "data_config", "sample_config")):
        return "config"
    if any(k in combined for k in ("tokenizer", "tokeniz")):
        return "tokenizer"
    if any(k in combined for k in ("train.bin", "val.bin", "shard", "meta.json",
                                    ".bin", "binary")):
        return "shards"
    if any(k in combined for k in ("corpus", "data/processed", "cleaning", "input")):
        return "data"
    if any(k in combined for k in ("checkpoint", "latest.pt", "best.pt",
                                    "safetensors", ".pt")):
        return "checkpoint"
    if any(k in combined for k in ("train_log", "jsonl", "training log")):
        return "training_log"
    if any(k in combined for k in ("inference", "sample_config", "prompt",
                                    "interactive")):
        return "inference"
    if any(k in combined for k in ("pytorch", "numpy", "numpy", "torch",
                                    "tokenizers library", "safetensors library",
                                    "dependency", "install", "import")):
        return "dependency"
    return "unknown"


def get_priority_for_health_result(result: HealthCheckResult, category: str) -> int:
    """Return a priority number (lower = more urgent)."""
    severity_base = {"critical": 10, "high": 20, "medium": 40, "low": 60, "info": 80}
    base = severity_base.get(result.severity, 50)

    # Category adjustments
    if category == "config" and result.severity in ("critical", "high"):
        base -= 5
    elif category in ("tokenizer", "shards") and result.severity == "high":
        base -= 3
    elif category == "checkpoint" and result.status == "warning":
        pass  # keep normal
    elif category in ("checkpoint",) and "safetensors" in (result.name or "").lower():
        base = max(base, 80)  # optional safetensors → lower priority

    return max(1, base)


def build_manual_steps_for_result(result: HealthCheckResult, category: str) -> list[str]:
    """Build safe manual steps based on the category."""
    steps_map: dict[str, list[str]] = {
        "config": [
            "Open the related config file in a text editor.",
            "Check JSON syntax carefully — no trailing commas, no comments.",
            "Restore or add the missing field mentioned in the health check.",
            "Use relative paths only. Do not use absolute machine-specific paths.",
            "Run  python main.py --health-check  again after saving changes.",
        ],
        "tokenizer": [
            "Confirm data/processed/tokenizer.json exists.",
            "If missing, run  python main.py --mode prepare-data.",
            "If vocab size changed, retrain after regenerating data.",
            "Run  python main.py --health-check  again after fixing.",
        ],
        "shards": [
            "Confirm data/shards/train.bin, val.bin, and meta.json exist.",
            "If inconsistent, run  python main.py --mode prepare-data.",
            "After regenerating shards, run  python main.py --check-training-setup.",
            "Retrain if shard metadata changed significantly.",
        ],
        "data": [
            "Confirm raw .txt files exist in data/input/.",
            "Run  python main.py --mode prepare-data  to regenerate processed data.",
            "Check data_config.json paths are correct relative paths.",
        ],
        "checkpoint": [
            "Confirm checkpoints/latest.pt or checkpoints/best.pt exists.",
            "If missing, run  python main.py --mode train --train-iters 2.",
            "If model config changed after training, restore the old config or retrain.",
            "Do not overwrite checkpoints you may still need.",
        ],
        "training_log": [
            "Confirm logs/train_log.jsonl exists.",
            "If missing, run a short training smoke run to create it.",
            "If invalid JSONL lines exist, inspect the log manually before long training.",
            "Do not manually edit logs unless you understand JSONL formatting.",
        ],
        "inference": [
            "Check config/sample_config.json carefully.",
            "Confirm checkpoint_path and tokenizer_path point to existing files.",
            "Confirm prompt is not empty.",
            "Run  python main.py --check-inference  to verify readiness.",
        ],
        "dependency": [
            "Activate your project virtual environment.",
            "Install project dependencies:  pip install -r requirements.txt",
            "Run the command again after installation.",
        ],
        "unknown": [
            "Review the related health check message.",
            "Run  python main.py --health-check  again after making changes.",
        ],
    }
    return steps_map.get(category, steps_map["unknown"])


def build_command_for_result(result: HealthCheckResult, category: str) -> str | None:
    """Return one safe recommended command for a health result."""
    command_map: dict[str, str | None] = {
        "config":        None,   # manual edit is safer
        "tokenizer":     "python main.py --mode prepare-data",
        "shards":        "python main.py --mode prepare-data",
        "data":          "python main.py --mode prepare-data",
        "checkpoint":    "python main.py --mode train --train-iters 2",
        "training_log":  "python main.py --mode train --train-iters 2",
        "inference":     "python main.py --check-inference",
        "dependency":    "pip install -r requirements.txt",
        "workflow":      None,
        "unknown":       None,
    }
    cmd = command_map.get(category)

    # Override for payload mismatch — manual restore is safer
    if category == "checkpoint" and "model_config" in (result.name or "").lower():
        return None

    return cmd


def get_risk_level_for_result(result: HealthCheckResult, category: str) -> str:
    """Return the risk level of applying the suggested repair."""
    if category == "config":
        return "medium"   # manual edit can break JSON
    if category in ("shards", "tokenizer", "data"):
        return "medium"   # regeneration rewrites artifacts
    if category == "checkpoint" and "model_config" in (result.name or "").lower():
        return "high"     # mismatch may require full retrain
    if category == "checkpoint":
        return "low"      # training smoke run is safe
    if category == "training_log":
        return "low"
    if category == "inference":
        return "low"
    if category == "dependency":
        return "medium"
    return "low"


def build_safety_note_for_result(result: HealthCheckResult, category: str) -> str:
    """Return a safety caution note for the given category."""
    notes: dict[str, str] = {
        "config":       "Make a backup copy of the config file before manual edits.",
        "tokenizer":    "Data preparation may overwrite the tokenizer. Keep raw input files safe.",
        "shards":       "Regenerating shards changes training data layout. Retrain after major changes.",
        "data":         "Data preparation may overwrite processed artifacts and shards. Keep raw input files safe.",
        "checkpoint":   "Do not overwrite checkpoints you may need. Copy them before retraining if they are important.",
        "training_log": "Do not manually edit logs/train_log.jsonl unless you understand JSONL formatting.",
        "inference":    "Inference checks do not train or modify checkpoints.",
        "dependency":   "Install dependencies inside the correct virtual environment.",
        "unknown":      "Review the health check output carefully before making changes.",
    }
    return notes.get(category, notes["unknown"])


def build_prerequisites_for_result(result: HealthCheckResult, category: str) -> list[str]:
    """Return prerequisite hints for applying the suggested repair."""
    prereqs: dict[str, list[str]] = {
        "config":       ["All four config files should exist.", "Use a text editor that shows JSON errors."],
        "tokenizer":    ["Raw text files should exist in data/input/.", "Config files should be valid JSON."],
        "shards":       ["Config files must be valid JSON.", "Raw text files should be in data/input/.",
                         "Tokenizer may be regenerated if missing."],
        "data":         ["Raw .txt files must exist in data/input/."],
        "checkpoint":   ["Data shards must exist.", "Model config must be set before training.",
                         "Config files must be valid JSON."],
        "training_log": ["Data shards must exist.", "Model config must match shard metadata."],
        "inference":    ["A checkpoint must exist.", "Tokenizer must exist."],
        "dependency":   ["Activate the project virtual environment first.",
                         "Python 3.10 or higher is required."],
        "unknown":      [],
    }
    return prereqs.get(category, prereqs["unknown"])


def health_result_to_repair_suggestion(
    result: HealthCheckResult,
) -> RepairSuggestion | None:
    """Convert one HealthCheckResult into a RepairSuggestion, or None."""
    if result.status == "pass":
        return None
    if result.status == "skip":
        # Only create info suggestion for skipped dependency checks
        if "not installed" in (result.message or "").lower():
            return make_repair_suggestion(
                title            = f"Install missing dependency ({result.name})",
                category         = "dependency",
                priority         = 25,
                severity         = "medium",
                issue            = result.message,
                why_it_matters   = "Missing dependencies prevent health checks and may block training or inference.",
                recommended_command = "pip install -r requirements.txt",
                manual_steps     = build_manual_steps_for_result(result, "dependency"),
                prerequisites    = build_prerequisites_for_result(result, "dependency"),
                risk_level       = "medium",
                safety_note      = build_safety_note_for_result(result, "dependency"),
                related_check    = result.name,
            )
        return None

    # "fail" or "warning"
    category   = classify_health_result_category(result)
    priority   = get_priority_for_health_result(result, category)
    cmd        = build_command_for_result(result, category)
    steps      = build_manual_steps_for_result(result, category)
    risk       = get_risk_level_for_result(result, category)
    safety     = build_safety_note_for_result(result, category)
    prereqs    = build_prerequisites_for_result(result, category)

    # Build "why it matters" based on category
    why_map: dict[str, str] = {
        "config":       "Config issues block all pipeline stages — training, data prep, and inference will fail.",
        "tokenizer":    "Missing or invalid tokenizer blocks data preparation and inference.",
        "shards":       "Missing or inconsistent shards prevent training from starting.",
        "data":         "Raw data issues prevent tokenizer training and shard generation.",
        "checkpoint":   "Missing or incompatible checkpoints prevent inference and resume training.",
        "training_log": "Corrupt logs can make it hard to track training progress.",
        "inference":    "Inference config issues prevent model generation.",
        "dependency":   "Missing dependencies prevent health checks and pipeline commands.",
        "unknown":      "This issue may block related pipeline stages.",
    }
    why = why_map.get(category, why_map["unknown"])

    # Build a clean title
    name_short = (result.name or "Unknown check")[:60]
    verb = "Fix" if result.status == "fail" else "Review"
    title = f"{verb}: {name_short}"

    return make_repair_suggestion(
        title               = title,
        category            = category,
        priority            = priority,
        severity            = result.severity,
        issue               = result.message,
        why_it_matters      = why,
        recommended_command = cmd,
        manual_steps        = steps,
        prerequisites       = prereqs,
        risk_level          = risk,
        safety_note         = safety,
        related_check       = result.name,
        path                = result.path,
    )


def build_repair_suggestions(
    results: list[HealthCheckResult],
) -> list[RepairSuggestion]:
    """Convert health results to sorted, deduplicated repair suggestions."""
    suggestions: list[RepairSuggestion] = []
    seen: set[tuple[str, str | None, str | None]] = set()

    for r in results:
        s = health_result_to_repair_suggestion(r)
        if s is None:
            continue

        # Deduplication key: category + recommended_command + title
        key = (s.category, s.recommended_command, s.title[:40])
        if key in seen:
            continue
        seen.add(key)
        suggestions.append(s)

    # Sort by priority asc, then severity order
    sev_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
    suggestions.sort(key=lambda s: (s.priority, sev_order.get(s.severity, 5), s.category))
    return suggestions


def build_repair_plan(suggestions: list[RepairSuggestion]) -> RepairPlan:
    """Build the top-level RepairPlan from a list of suggestions."""
    critical = sum(1 for s in suggestions if s.severity == "critical")
    high     = sum(1 for s in suggestions if s.severity == "high")
    medium   = sum(1 for s in suggestions if s.severity == "medium")
    low      = sum(1 for s in suggestions if s.severity == "low")
    info     = sum(1 for s in suggestions if s.severity == "info")

    if critical > 0:
        overall = "urgent_repair_needed"
    elif high > 0:
        overall = "repair_recommended"
    elif medium + low > 0:
        overall = "review_recommended"
    else:
        overall = "no_action_needed"

    highest = min((s.priority for s in suggestions), default=None)

    return RepairPlan(
        project_name          = "ForgeMind Studio",
        engine_name           = "NanoText-Core",
        total_suggestions     = len(suggestions),
        critical              = critical,
        high                  = high,
        medium                = medium,
        low                   = low,
        info                  = info,
        highest_priority      = highest,
        overall_repair_status = overall,
    )


def group_repair_suggestions(
    suggestions: list[RepairSuggestion],
) -> dict[str, list[RepairSuggestion]]:
    """Group suggestions by category in display order."""
    order = ["config","dependency","data","tokenizer","shards","checkpoint",
             "training_log","inference","workflow","unknown"]
    groups: dict[str, list[RepairSuggestion]] = {cat: [] for cat in order}

    for s in suggestions:
        cat = s.category if s.category in groups else "unknown"
        groups[cat].append(s)

    # Remove empty groups
    return {cat: items for cat, items in groups.items() if items}


# ---------------------------------------------------------------------------
# Repair plan printers
# ---------------------------------------------------------------------------

_REPAIR_STATUS_ICONS = {
    "no_action_needed":    "🟢 no action needed",
    "review_recommended":  "🟡 review recommended",
    "repair_recommended":  "🟠 repair recommended",
    "urgent_repair_needed": "🔴 urgent repair needed",
}


def print_repair_plan_summary(plan: RepairPlan) -> None:
    """Print the top-level repair plan summary table."""
    icon = _REPAIR_STATUS_ICONS.get(plan.overall_repair_status, plan.overall_repair_status)
    print_config_table(
        "Safe Repair Plan Summary",
        {
            "Project":           plan.project_name,
            "Engine":            plan.engine_name,
            "Total Suggestions": plan.total_suggestions,
            "Critical":          plan.critical,
            "High":              plan.high,
            "Medium":            plan.medium,
            "Low":               plan.low,
            "Info":              plan.info,
            "Highest Priority":  plan.highest_priority if plan.highest_priority is not None else "N/A",
            "Repair Status":     icon,
        },
    )


def print_repair_suggestions_table(
    title: str,
    suggestions: list[RepairSuggestion],
) -> None:
    """Print a compact table of repair suggestions for one category."""
    rows: dict[str, str] = {}
    sev_icons = {"critical": "🔥", "high": "🔴", "medium": "🟠", "low": "🟡", "info": "🔵"}
    risk_icons = {"high": "⚠️ high", "medium": "🔸 med", "low": "✔ low"}

    for s in suggestions:
        sev  = sev_icons.get(s.severity, "•")
        risk = risk_icons.get(s.risk_level, s.risk_level)
        cmd  = s.recommended_command or "manual steps"
        line = f"{sev} [{risk}] — {s.issue[:80]}"
        if s.path:
            line += f"  [{s.path}]"
        line += f"  →  {cmd}"
        rows[f"[P{s.priority}] {s.title}"] = line
    print_config_table(title, rows)


def print_repair_details(
    suggestions: list[RepairSuggestion],
    *,
    max_items: int = 12,
) -> None:
    """Print detailed repair instructions for highest-priority suggestions."""
    to_show = suggestions[:max_items]

    for i, s in enumerate(to_show, 1):
        lines = [
            f"\n{'='*60}",
            f"  #{i} — {s.title}",
            f"  Severity: {s.severity}   Risk: {s.risk_level}   Priority: {s.priority}",
            f"{'='*60}",
            f"  Issue:          {s.issue}",
            f"  Why it matters: {s.why_it_matters}",
        ]
        if s.recommended_command:
            lines.append(f"  Command:        {s.recommended_command}")
        if s.manual_steps:
            lines.append("  Manual steps:")
            for step in s.manual_steps:
                lines.append(f"    • {step}")
        if s.prerequisites:
            lines.append("  Prerequisites:")
            for pre in s.prerequisites:
                lines.append(f"    - {pre}")
        if s.safety_note:
            lines.append(f"  Safety note:    {s.safety_note}")
        if s.path:
            lines.append(f"  Path:           {s.path}")
        print_info("\n".join(lines))

    if len(suggestions) > max_items:
        print_warning(
            f"More suggestions exist ({len(suggestions) - max_items} additional). "
            "Resolve the highest-priority items first, then rerun  "
            "python main.py --health-check  and  python main.py --repair-plan."
        )


# ---------------------------------------------------------------------------
# Shared health collection helper (used by both deep checks and repair plan)
# ---------------------------------------------------------------------------


def collect_deep_health_results() -> tuple[dict[str, Any], list[HealthCheckResult]]:
    """Run all deep health check groups and return (configs, all_results)."""
    all_results: list[HealthCheckResult] = []

    configs, config_results = run_config_health_checks()
    all_results.extend(config_results)

    cross_results = run_cross_config_consistency_checks(configs)
    all_results.extend(cross_results)

    tok_results = run_tokenizer_health_checks(configs)
    all_results.extend(tok_results)

    metadata, meta_results = run_shard_metadata_health_checks(configs)
    all_results.extend(meta_results)

    bin_results = run_binary_shard_health_checks(configs=configs, metadata=metadata)
    all_results.extend(bin_results)

    ckpt_results = run_checkpoint_payload_health_checks(configs)
    all_results.extend(ckpt_results)

    log_results = run_training_log_health_checks(configs)
    all_results.extend(log_results)

    inf_results = run_inference_readiness_health_checks(configs)
    all_results.extend(inf_results)

    return configs, all_results


# ---------------------------------------------------------------------------
# Safe repair plan orchestrator
# ---------------------------------------------------------------------------


def run_safe_repair_plan() -> dict[str, Any]:
    """Generate a read-only repair plan from deep health check results.

    Runs all deep health checks, converts failures/warnings into grouped,
    prioritised repair suggestions with commands and manual steps.

    Does NOT modify any files, execute commands, or repair anything.

    Returns:
        dict: health_report, repair_plan, suggestions.
    """
    safe_print_step("validation", "🧰 ForgeMind Studio Safe Repair Plan")

    # Run health checks (re-using shared helper)
    _configs, all_results = collect_deep_health_results()

    # Build health report
    health_report = build_health_report(all_results)
    print_health_report_summary(health_report)

    # Build repair suggestions
    suggestions = build_repair_suggestions(all_results)
    plan        = build_repair_plan(suggestions)

    print_repair_plan_summary(plan)

    if not suggestions:
        print_success(
            "No repair suggestions needed. Project health looks good."
        )
    else:
        # Print grouped tables
        groups = group_repair_suggestions(suggestions)
        for cat, items in groups.items():
            if items:
                print_repair_suggestions_table(
                    f"Repair Suggestions — {cat.replace('_', ' ').title()}",
                    items,
                )

        # Print detailed instructions for top items
        print_repair_details(suggestions, max_items=12)

    print_warning(
        "This repair plan is read-only. No files were modified and "
        "no commands were executed."
    )

    return {
        "health_report": asdict(health_report),
        "repair_plan":   asdict(plan),
        "suggestions":   [asdict(s) for s in suggestions],
    }


# ---------------------------------------------------------------------------
# ── STEP 24: DIAGNOSTICS EXPORT AND PHASE 6 POLISH ───────────────────────
# ---------------------------------------------------------------------------


@dataclass
class DiagnosticsExportResult:
    """Metadata for one exported diagnostics report file.

    Attributes:
        report_type:   ``"dashboard"``, ``"health"``, ``"repair_plan"``,
                       or ``"combined"``.
        export_format: ``"json"`` or ``"markdown"``.
        path:          Project-relative POSIX path string.
        size_bytes:    File size in bytes after writing.
        created_at:    UTC ISO timestamp string.
    """

    report_type: str
    export_format: str
    path: str
    size_bytes: int
    created_at: str


@dataclass
class DiagnosticsExportBundle:
    """Summary of all report files written in one export run.

    Attributes:
        export_format: ``"json"``, ``"markdown"``, or ``"all"``.
        created_at:    UTC ISO timestamp string.
        reports:       List of :class:`DiagnosticsExportResult` metadata.
        output_dir:    Project-relative POSIX path to the reports directory.
    """

    export_format: str
    created_at: str
    reports: list[DiagnosticsExportResult]
    output_dir: str


# ---------------------------------------------------------------------------
# Export helpers
# ---------------------------------------------------------------------------


def get_utc_timestamp_slug() -> str:
    """Return a UTC timestamp string safe for use in filenames.

    Format: ``YYYYMMDD_HHMMSS_UTC``

    Returns:
        str: e.g. ``"20260710_083000_UTC"``
    """
    now = datetime.now(tz=timezone.utc)
    return now.strftime("%Y%m%d_%H%M%S_UTC")


def ensure_diagnostics_report_dir() -> Path:
    """Create ``reports/diagnostics/`` if it does not exist and return it.

    Returns:
        Path: Absolute path to the diagnostics reports directory.
    """
    DIAGNOSTICS_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    return DIAGNOSTICS_REPORTS_DIR


def make_json_safe(value: Any) -> Any:
    """Recursively convert a value to a JSON-serialisable type.

    - dataclass → ``asdict()`` then recurse
    - Path → relative string
    - dict/list/tuple → recurse
    - int/float/str/bool/None → unchanged
    - anything else → ``str(value)``

    Does NOT include tensors, raw state dicts, or binary data.
    """
    if hasattr(value, "__dataclass_fields__"):
        return make_json_safe(asdict(value))
    if isinstance(value, Path):
        return make_relative_path(value)
    if isinstance(value, dict):
        return {str(k): make_json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [make_json_safe(item) for item in value]
    if isinstance(value, (int, float, str, bool)) or value is None:
        return value
    return str(value)


def _unique_filename(directory: Path, stem: str, suffix: str) -> Path:
    """Return a unique filename — appends _1, _2, … on collision."""
    candidate = directory / f"{stem}{suffix}"
    if not candidate.exists():
        return candidate
    counter = 1
    while True:
        candidate = directory / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def write_json_report(
    *,
    report_type: str,
    data: dict[str, Any],
    output_dir: Path,
    timestamp_slug: str,
) -> DiagnosticsExportResult:
    """Write a JSON diagnostics report file.

    Args:
        report_type:    Short type label used in the filename.
        data:           Report data to serialise.
        output_dir:     Absolute path to the output directory.
        timestamp_slug: UTC timestamp slug for the filename.

    Returns:
        DiagnosticsExportResult: Metadata of the written file.
    """
    stem     = f"forgemind_{report_type}_{timestamp_slug}"
    filepath = _unique_filename(output_dir, stem, ".json")

    safe_data = make_json_safe(data)
    safe_data["_export_meta"] = {
        "report_type":   report_type,
        "export_format": "json",
        "created_at":    datetime.now(tz=timezone.utc).isoformat(),
        "project":       "ForgeMind Studio",
        "note":          "Read-only diagnostics report. No model weights or raw data included.",
    }

    content = json.dumps(safe_data, indent=2, ensure_ascii=False)
    filepath.write_text(content, encoding="utf-8")

    if not filepath.exists() or filepath.stat().st_size == 0:
        raise RuntimeError(f"JSON report not created or empty: {filepath}")

    return DiagnosticsExportResult(
        report_type   = report_type,
        export_format = "json",
        path          = make_relative_path(filepath),
        size_bytes    = filepath.stat().st_size,
        created_at    = datetime.now(tz=timezone.utc).isoformat(),
    )


# ---------------------------------------------------------------------------
# Markdown formatting helpers
# ---------------------------------------------------------------------------


def markdown_escape(text: Any) -> str:
    """Return a Markdown-table-safe string."""
    s = str(text) if not isinstance(text, str) else text
    s = s.replace("\n", " ").replace("\r", " ")
    s = s.replace("|", "\\|")
    return s


def markdown_table(headers: list[str], rows: list[list[Any]]) -> str:
    """Build a standard Markdown table string."""
    lines: list[str] = []
    lines.append("| " + " | ".join(markdown_escape(h) for h in headers) + " |")
    lines.append("| " + " | ".join("---" for _ in headers) + " |")
    for row in rows:
        lines.append("| " + " | ".join(markdown_escape(c) for c in row) + " |")
    return "\n".join(lines)


def format_dashboard_markdown(data: dict[str, Any]) -> str:
    """Format dashboard export data as a Markdown report."""
    ts  = data.get("created_at", "N/A")
    out: list[str] = [
        "# ForgeMind Studio Dashboard Report",
        f"\nCreated: {ts}",
        "\n---\n",
    ]

    summary = data.get("summary", {})
    if summary:
        out.append("## Project Summary\n")
        rows = [[k, v] for k, v in summary.items()]
        out.append(markdown_table(["Field", "Value"], rows))
        out.append("")

    for section_key, title in [
        ("folders",     "Core Folders"),
        ("configs",     "Config Files"),
        ("data",        "Data and Tokenizer Artifacts"),
        ("model",       "Model Modules"),
        ("training",    "Training Engine"),
        ("checkpoints", "Checkpoints"),
        ("logs",        "Logs"),
        ("inference",   "Inference"),
    ]:
        items = data.get(section_key, [])
        if items:
            out.append(f"\n## {title}\n")
            rows = [[s.get("name", ""), s.get("status", ""), s.get("message", ""),
                     s.get("path", "") or ""]
                    for s in items]
            out.append(markdown_table(["Name", "Status", "Message", "Path"], rows))

    actions = data.get("recommended_next_actions", [])
    if actions:
        out.append("\n## Recommended Next Actions\n")
        for i, a in enumerate(actions, 1):
            out.append(f"{i}. {a}")

    out.append("\n---\n")
    out.append("*This report is read-only and did not modify any project files.*")
    return "\n".join(out)


def format_health_markdown(data: dict[str, Any]) -> str:
    """Format deep health check data as a Markdown report."""
    ts  = data.get("created_at", "N/A")
    out: list[str] = [
        "# ForgeMind Studio Deep Health Report",
        f"\nCreated: {ts}",
        "\n---\n",
    ]

    report = data.get("report", {})
    if report:
        out.append("## Health Report Summary\n")
        rows = [[k, v] for k, v in report.items()]
        out.append(markdown_table(["Field", "Value"], rows))
        out.append("")

    results = data.get("results", [])
    if results:
        out.append("\n## Health Check Results\n")
        rows = [
            [r.get("name",""), r.get("status",""), r.get("severity",""),
             r.get("message","")[:100], r.get("recommendation","") or "", r.get("path","") or ""]
            for r in results
        ]
        out.append(markdown_table(["Check", "Status", "Severity", "Message", "Recommendation", "Path"], rows))

    actions = data.get("next_actions", [])
    if actions:
        out.append("\n## Recommended Next Actions\n")
        for i, a in enumerate(actions, 1):
            out.append(f"{i}. {a}")

    out.append("\n---\n")
    out.append("*Deep health checks are read-only. No files were modified.*")
    return "\n".join(out)


def format_repair_markdown(data: dict[str, Any]) -> str:
    """Format safe repair plan data as a Markdown report."""
    ts  = data.get("created_at", "N/A")
    out: list[str] = [
        "# ForgeMind Studio Safe Repair Plan",
        f"\nCreated: {ts}",
        "\n---\n",
    ]

    health_report = data.get("health_report", {})
    if health_report:
        out.append("## Health Overview\n")
        rows = [[k, v] for k, v in health_report.items()]
        out.append(markdown_table(["Field", "Value"], rows))
        out.append("")

    repair_plan = data.get("repair_plan", {})
    if repair_plan:
        out.append("\n## Repair Plan Summary\n")
        rows = [[k, v] for k, v in repair_plan.items()]
        out.append(markdown_table(["Field", "Value"], rows))
        out.append("")

    suggestions = data.get("suggestions", [])
    if suggestions:
        out.append("\n## Repair Suggestions\n")
        rows = [
            [s.get("title","")[:60], s.get("category",""), s.get("priority",""),
             s.get("severity",""), s.get("risk_level",""), s.get("issue","")[:80]]
            for s in suggestions
        ]
        out.append(markdown_table(["Title", "Category", "Priority", "Severity", "Risk", "Issue"], rows))

        out.append("\n## Detailed Repair Instructions\n")
        for i, s in enumerate(suggestions[:12], 1):
            out.append(f"\n### #{i} — {s.get('title','')}")
            out.append(f"- **Category:** {s.get('category','')}")
            out.append(f"- **Priority:** {s.get('priority','')}")
            out.append(f"- **Severity:** {s.get('severity','')}")
            out.append(f"- **Risk Level:** {s.get('risk_level','')}")
            out.append(f"- **Issue:** {s.get('issue','')}")
            out.append(f"- **Why it matters:** {s.get('why_it_matters','')}")
            cmd = s.get("recommended_command")
            if cmd:
                out.append(f"\n**Recommended Command:**\n```\n{cmd}\n```")
            steps = s.get("manual_steps") or []
            if steps:
                out.append("\n**Manual Steps:**")
                for step in steps:
                    out.append(f"- {step}")
            prereqs = s.get("prerequisites") or []
            if prereqs:
                out.append("\n**Prerequisites:**")
                for pre in prereqs:
                    out.append(f"- {pre}")
            note = s.get("safety_note")
            if note:
                out.append(f"\n> **Safety Note:** {note}")
            path = s.get("path")
            if path:
                out.append(f"\n- **Path:** `{path}`")

    out.append("\n---\n")
    out.append("*This repair plan is advisory only. No commands were executed and no files were modified.*")
    return "\n".join(out)


def write_markdown_report(
    *,
    report_type: str,
    markdown_text: str,
    output_dir: Path,
    timestamp_slug: str,
) -> DiagnosticsExportResult:
    """Write a Markdown diagnostics report file."""
    stem     = f"forgemind_{report_type}_{timestamp_slug}"
    filepath = _unique_filename(output_dir, stem, ".md")

    filepath.write_text(markdown_text, encoding="utf-8")

    if not filepath.exists() or filepath.stat().st_size == 0:
        raise RuntimeError(f"Markdown report not created or empty: {filepath}")

    return DiagnosticsExportResult(
        report_type   = report_type,
        export_format = "markdown",
        path          = make_relative_path(filepath),
        size_bytes    = filepath.stat().st_size,
        created_at    = datetime.now(tz=timezone.utc).isoformat(),
    )


# ---------------------------------------------------------------------------
# Export data collectors
# ---------------------------------------------------------------------------


def collect_dashboard_export_data() -> dict[str, Any]:
    """Collect dashboard data without printing anything."""
    folder_statuses     = collect_folder_statuses()
    config_statuses     = collect_config_statuses()
    data_statuses       = collect_data_artifact_statuses()
    model_statuses      = collect_model_statuses()
    training_statuses   = collect_training_statuses()
    checkpoint_statuses = collect_checkpoint_statuses()
    log_statuses        = collect_log_statuses()
    inference_statuses  = collect_inference_statuses()
    command_statuses    = collect_command_statuses()

    summary = build_dashboard_summary(
        config_statuses     = config_statuses,
        data_statuses       = data_statuses,
        checkpoint_statuses = checkpoint_statuses,
        log_statuses        = log_statuses,
    )
    actions = get_recommended_next_actions(
        config_statuses     = config_statuses,
        data_statuses       = data_statuses,
        checkpoint_statuses = checkpoint_statuses,
        log_statuses        = log_statuses,
    )

    return {
        "created_at":               datetime.now(tz=timezone.utc).isoformat(),
        "summary":                  asdict(summary),
        "folders":                  [asdict(s) for s in folder_statuses],
        "configs":                  [asdict(s) for s in config_statuses],
        "data":                     [asdict(s) for s in data_statuses],
        "model":                    [asdict(s) for s in model_statuses],
        "training":                 [asdict(s) for s in training_statuses],
        "checkpoints":              [asdict(s) for s in checkpoint_statuses],
        "logs":                     [asdict(s) for s in log_statuses],
        "inference":                [asdict(s) for s in inference_statuses],
        "commands":                 [asdict(s) for s in command_statuses],
        "recommended_next_actions": actions,
    }


def collect_health_export_data() -> dict[str, Any]:
    """Collect deep health check data without printing anything."""
    _configs, all_results = collect_deep_health_results()
    report  = build_health_report(all_results)
    actions = get_health_next_actions(all_results)

    return {
        "created_at":   datetime.now(tz=timezone.utc).isoformat(),
        "report":       asdict(report),
        "results":      [asdict(r) for r in all_results],
        "next_actions": actions,
    }


def collect_repair_export_data() -> dict[str, Any]:
    """Collect repair plan data without printing anything."""
    _configs, all_results = collect_deep_health_results()
    health_report = build_health_report(all_results)
    suggestions   = build_repair_suggestions(all_results)
    plan          = build_repair_plan(suggestions)
    groups        = group_repair_suggestions(suggestions)

    return {
        "created_at":        datetime.now(tz=timezone.utc).isoformat(),
        "health_report":     asdict(health_report),
        "repair_plan":       asdict(plan),
        "suggestions":       [asdict(s) for s in suggestions],
        "grouped_suggestions": {cat: [asdict(s) for s in items]
                                for cat, items in groups.items()},
    }


# ---------------------------------------------------------------------------
# Export orchestrators
# ---------------------------------------------------------------------------


def export_single_report(
    *,
    report_type: str,
    export_format: str,
    output_dir: Path,
    timestamp_slug: str,
) -> list[DiagnosticsExportResult]:
    """Export one report type in the requested format(s).

    Args:
        report_type:    ``"dashboard"``, ``"health"``, or ``"repair_plan"``.
        export_format:  ``"json"``, ``"markdown"``, or ``"all"``.
        output_dir:     Absolute path to the output directory.
        timestamp_slug: UTC timestamp slug for filenames.

    Returns:
        list[DiagnosticsExportResult]: One or two results.
    """
    data_collectors = {
        "dashboard":   collect_dashboard_export_data,
        "health":      collect_health_export_data,
        "repair_plan": collect_repair_export_data,
    }
    md_formatters = {
        "dashboard":   format_dashboard_markdown,
        "health":      format_health_markdown,
        "repair_plan": format_repair_markdown,
    }

    if report_type not in data_collectors:
        raise ValidationError(
            f"export_single_report: unknown report_type '{report_type}'. "
            "Must be 'dashboard', 'health', or 'repair_plan'."
        )

    data     = data_collectors[report_type]()
    results: list[DiagnosticsExportResult] = []

    if export_format in ("json", "all"):
        results.append(write_json_report(
            report_type    = report_type,
            data           = data,
            output_dir     = output_dir,
            timestamp_slug = timestamp_slug,
        ))

    if export_format in ("markdown", "all"):
        md_text = md_formatters[report_type](data)
        results.append(write_markdown_report(
            report_type    = report_type,
            markdown_text  = md_text,
            output_dir     = output_dir,
            timestamp_slug = timestamp_slug,
        ))

    return results


def export_diagnostics_reports(
    *,
    export_format: str = "all",
    include_dashboard: bool = True,
    include_health: bool = True,
    include_repair_plan: bool = True,
) -> DiagnosticsExportBundle:
    """Export diagnostics reports to the local reports directory.

    This is the only function that creates report files.  It is called only
    when the user explicitly runs an export command.

    Args:
        export_format:       ``"json"``, ``"markdown"``, or ``"all"``.
        include_dashboard:   Export the dashboard report.
        include_health:      Export the deep health report.
        include_repair_plan: Export the repair plan report.

    Returns:
        DiagnosticsExportBundle: Metadata for all written files.
    """
    if export_format not in ("json", "markdown", "all"):
        raise ValidationError(
            f"export_diagnostics_reports: invalid export_format '{export_format}'. "
            "Must be 'json', 'markdown', or 'all'."
        )

    output_dir     = ensure_diagnostics_report_dir()
    timestamp_slug = get_utc_timestamp_slug()
    created_at     = datetime.now(tz=timezone.utc).isoformat()
    all_results: list[DiagnosticsExportResult] = []

    if include_dashboard:
        all_results.extend(export_single_report(
            report_type    = "dashboard",
            export_format  = export_format,
            output_dir     = output_dir,
            timestamp_slug = timestamp_slug,
        ))

    if include_health:
        all_results.extend(export_single_report(
            report_type    = "health",
            export_format  = export_format,
            output_dir     = output_dir,
            timestamp_slug = timestamp_slug,
        ))

    if include_repair_plan:
        all_results.extend(export_single_report(
            report_type    = "repair_plan",
            export_format  = export_format,
            output_dir     = output_dir,
            timestamp_slug = timestamp_slug,
        ))

    return DiagnosticsExportBundle(
        export_format = export_format,
        created_at    = created_at,
        reports       = all_results,
        output_dir    = make_relative_path(output_dir),
    )


def print_export_summary(bundle: DiagnosticsExportBundle) -> None:
    """Print the export summary table."""
    print_config_table(
        "Diagnostics Export Summary",
        {
            "Export Format":  bundle.export_format,
            "Output Directory": bundle.output_dir,
            "Created At":     bundle.created_at,
            "Reports Created": len(bundle.reports),
        },
    )

    report_rows: dict[str, str] = {}
    for r in bundle.reports:
        label = f"{r.report_type} ({r.export_format})"
        report_rows[label] = f"{r.path}  ({r.size_bytes:,} bytes)"
    print_config_table("Exported Files", report_rows)

    print_success("Diagnostics reports exported successfully.")
    print_warning(
        "Reports are local files only. No cloud upload, repair, training, "
        "or generation was performed."
    )


def run_diagnostics_export(export_format: str = "all") -> dict[str, Any]:
    """Export all diagnostics reports to reports/diagnostics/.

    This is the explicit export action.  It creates files under
    ``reports/diagnostics/`` only when called directly.

    Args:
        export_format: ``"json"``, ``"markdown"``, or ``"all"``.

    Returns:
        dict: JSON-safe bundle data.
    """
    safe_print_step("validation", "🧾 ForgeMind Studio Diagnostics Export")

    bundle = export_diagnostics_reports(export_format=export_format)
    print_export_summary(bundle)

    return make_json_safe(asdict(bundle))
