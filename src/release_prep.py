"""
ForgeMind Studio — release_prep.py

Phase 7, Step 27: Release Documentation and Packaging Preparation.

This module provides a read-only release readiness summary.
It inspects whether key release docs, tests, configs, and safety files exist.

What this module does NOT do:
  - Build a package or wheel
  - Create a release zip or archive
  - Create an installer
  - Publish anything
  - Train or generate text
  - Modify any project files

Run directly:
    python -m src.release_prep
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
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
from src.paths import PROJECT_ROOT, CONFIG_DIR

# Derive DOCS_DIR from PROJECT_ROOT (not all path modules export it)
try:
    from src.paths import DOCS_DIR
except ImportError:
    DOCS_DIR = PROJECT_ROOT / "docs"

TESTS_DIR = PROJECT_ROOT / "tests"


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------


@dataclass
class ReleasePrepStatus:
    """One item in the release readiness checklist.

    Attributes:
        name:    Human-readable label.
        status:  One of ``"ready"``, ``"missing"``, ``"warning"``,
                 ``"not_applicable"``.
        message: Short explanation.
        path:    Project-relative POSIX path, or ``None``.
    """

    name: str
    status: str
    message: str
    path: str | None = None


@dataclass
class ReleasePrepSummary:
    """Top-level release readiness counts.

    Attributes:
        project_name:    ``"ForgeMind Studio"``
        version:         Project version string.
        docs_ready:      Number of release docs that exist.
        docs_total:      Total release docs expected.
        tests_ready:     Number of test files that exist.
        tests_total:     Total test files expected.
        configs_ready:   Number of config/meta files that exist.
        configs_total:   Total config/meta files expected.
        overall_status:  ``"ready_for_packaging_prep"``,
                         ``"needs_documentation"``, ``"needs_tests"``,
                         ``"needs_setup"``, or ``"unknown"``.
    """

    project_name: str
    version: str
    docs_ready: int
    docs_total: int
    tests_ready: int
    tests_total: int
    configs_ready: int
    configs_total: int
    overall_status: str


# ---------------------------------------------------------------------------
# Path helper
# ---------------------------------------------------------------------------


def make_relative_path(path: Path) -> str:
    """Return a POSIX-style relative path string anchored at PROJECT_ROOT."""
    try:
        return path.relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return str(path)


# ---------------------------------------------------------------------------
# Single file status helper
# ---------------------------------------------------------------------------


def file_status(
    name: str,
    path: Path,
    *,
    required: bool = True,
) -> ReleasePrepStatus:
    """Return a ReleasePrepStatus for a single file path.

    Args:
        name:     Human-readable label.
        path:     Absolute path to check.
        required: If True, missing → ``"missing"``; else → ``"warning"``.

    Returns:
        ReleasePrepStatus: Status without reading file contents.
    """
    if path.is_file():
        return ReleasePrepStatus(
            name    = name,
            status  = "ready",
            message = "Found.",
            path    = make_relative_path(path),
        )
    return ReleasePrepStatus(
        name    = name,
        status  = "missing" if required else "warning",
        message = "Missing required release-prep file." if required else "Optional file missing.",
        path    = make_relative_path(path),
    )


# ---------------------------------------------------------------------------
# Status collection functions
# ---------------------------------------------------------------------------


def collect_release_doc_statuses() -> list[ReleasePrepStatus]:
    """Check all release documentation files."""
    docs = [
        ("README.md",                 PROJECT_ROOT / "README.md",             True),
        ("docs/SETUP.md",             DOCS_DIR / "SETUP.md",                  True),
        ("docs/TRAINING_GUIDE.md",    DOCS_DIR / "TRAINING_GUIDE.md",         True),
        ("docs/INFERENCE_GUIDE.md",   DOCS_DIR / "INFERENCE_GUIDE.md",        True),
        ("docs/TROUBLESHOOTING.md",   DOCS_DIR / "TROUBLESHOOTING.md",        True),
        ("docs/COMMAND_MAP.md",       DOCS_DIR / "COMMAND_MAP.md",            True),
        ("docs/PACKAGING_GUIDE.md",   DOCS_DIR / "PACKAGING_GUIDE.md",        True),
        ("docs/RELEASE_CHECKLIST.md", DOCS_DIR / "RELEASE_CHECKLIST.md",      True),
        ("docs/OFFLINE_USAGE.md",     DOCS_DIR / "OFFLINE_USAGE.md",          True),
        ("docs/SAFETY_AND_PRIVACY.md",DOCS_DIR / "SAFETY_AND_PRIVACY.md",     True),
        ("docs/CHANGELOG.md",         DOCS_DIR / "CHANGELOG.md",              True),
    ]
    return [file_status(name, path, required=req) for name, path, req in docs]


def collect_release_test_statuses() -> list[ReleasePrepStatus]:
    """Check all test foundation files."""
    tests = [
        ("tests/conftest.py",             TESTS_DIR / "conftest.py",             True),
        ("tests/test_imports.py",         TESTS_DIR / "test_imports.py",         True),
        ("tests/test_cli_smoke.py",       TESTS_DIR / "test_cli_smoke.py",       True),
        ("tests/test_cli_safety.py",      TESTS_DIR / "test_cli_safety.py",      True),
        ("tests/test_error_hardening.py", TESTS_DIR / "test_error_hardening.py", True),
        ("tests/test_release_prep.py",    TESTS_DIR / "test_release_prep.py",    True),
        ("src/test_runner.py",            PROJECT_ROOT / "src" / "test_runner.py", True),
    ]
    return [file_status(name, path, required=req) for name, path, req in tests]


def collect_release_config_statuses() -> list[ReleasePrepStatus]:
    """Check project metadata and config files."""
    items = [
        ("pyproject.toml",           PROJECT_ROOT / "pyproject.toml",            True),
        ("requirements.txt",         PROJECT_ROOT / "requirements.txt",          True),
        (".gitignore",               PROJECT_ROOT / ".gitignore",                True),
        ("config/data_config.json",  CONFIG_DIR / "data_config.json",            True),
        ("config/model_config.json", CONFIG_DIR / "model_config.json",           True),
        ("config/train_config.json", CONFIG_DIR / "train_config.json",           True),
        ("config/sample_config.json",CONFIG_DIR / "sample_config.json",          True),
        ("LICENSE",                  PROJECT_ROOT / "LICENSE",                   False),
    ]
    return [file_status(name, path, required=req) for name, path, req in items]


def collect_distribution_safety_statuses() -> list[ReleasePrepStatus]:
    """Warn about runtime artifact folders that may contain private data."""
    artifact_dirs = [
        ("checkpoints/",          PROJECT_ROOT / "checkpoints"),
        ("data/input/",           PROJECT_ROOT / "data" / "input"),
        ("data/processed/",       PROJECT_ROOT / "data" / "processed"),
        ("data/shards/",          PROJECT_ROOT / "data" / "shards"),
        ("logs/",                 PROJECT_ROOT / "logs"),
        ("reports/diagnostics/",  PROJECT_ROOT / "reports" / "diagnostics"),
    ]
    results: list[ReleasePrepStatus] = []
    for name, path in artifact_dirs:
        if path.is_dir():
            results.append(ReleasePrepStatus(
                name    = name,
                status  = "warning",
                message = "Runtime artifact folder exists. Review before public distribution.",
                path    = make_relative_path(path),
            ))
        else:
            results.append(ReleasePrepStatus(
                name    = name,
                status  = "not_applicable",
                message = "Runtime artifact folder not present or not created yet.",
                path    = make_relative_path(path),
            ))
    return results


# ---------------------------------------------------------------------------
# Summary builder
# ---------------------------------------------------------------------------


def _read_version() -> str:
    """Try to read version from pyproject.toml, fall back to '0.1.0'."""
    try:
        import re
        toml_path = PROJECT_ROOT / "pyproject.toml"
        if toml_path.is_file():
            text = toml_path.read_text(encoding="utf-8")
            m = re.search(r'version\s*=\s*"([^"]+)"', text)
            if m:
                return m.group(1)
    except Exception:  # noqa: BLE001
        pass
    return "0.1.0"


def build_release_prep_summary(
    *,
    doc_statuses: list[ReleasePrepStatus],
    test_statuses: list[ReleasePrepStatus],
    config_statuses: list[ReleasePrepStatus],
) -> ReleasePrepSummary:
    """Build the top-level ReleasePrepSummary from collected statuses."""
    docs_ready    = sum(1 for s in doc_statuses    if s.status == "ready")
    tests_ready   = sum(1 for s in test_statuses   if s.status == "ready")
    configs_ready = sum(1 for s in config_statuses if s.status == "ready")

    # Required items only
    required_docs_missing    = any(s.status == "missing" for s in doc_statuses)
    required_tests_missing   = any(s.status == "missing" for s in test_statuses)
    required_configs_missing = any(s.status == "missing" for s in config_statuses
                                   if "config" in s.name.lower() or "pyproject" in s.name)

    if required_configs_missing:
        overall = "needs_setup"
    elif required_docs_missing:
        overall = "needs_documentation"
    elif required_tests_missing:
        overall = "needs_tests"
    else:
        overall = "ready_for_packaging_prep"

    return ReleasePrepSummary(
        project_name  = "ForgeMind Studio",
        version       = _read_version(),
        docs_ready    = docs_ready,
        docs_total    = len(doc_statuses),
        tests_ready   = tests_ready,
        tests_total   = len(test_statuses),
        configs_ready = configs_ready,
        configs_total = len(config_statuses),
        overall_status = overall,
    )


# ---------------------------------------------------------------------------
# Next actions
# ---------------------------------------------------------------------------


def get_release_next_actions(
    *,
    summary: ReleasePrepSummary,
    doc_statuses: list[ReleasePrepStatus],
    test_statuses: list[ReleasePrepStatus],
    config_statuses: list[ReleasePrepStatus],
    safety_statuses: list[ReleasePrepStatus],
) -> list[str]:
    """Return prioritised release preparation next actions."""
    actions: list[str] = []

    missing_configs = [s for s in config_statuses if s.status == "missing"
                       and "config" in s.name.lower()]
    if missing_configs:
        names = ", ".join(s.name for s in missing_configs)
        actions.append(f"Restore missing config files ({names}) before packaging.")

    missing_docs = [s for s in doc_statuses if s.status == "missing"]
    if missing_docs:
        names = ", ".join(s.name for s in missing_docs[:4])
        actions.append(f"Create or update missing release documentation: {names}.")

    missing_tests = [s for s in test_statuses if s.status == "missing"]
    if missing_tests:
        names = ", ".join(s.name for s in missing_tests)
        actions.append(
            f"Restore missing test files ({names}). "
            "Then run  python main.py --run-tests --smoke-tests."
        )

    warning_safety = [s for s in safety_statuses if s.status == "warning"]
    if warning_safety:
        actions.append(
            "Review runtime artifact folders (checkpoints, data, logs, reports) "
            "before public distribution — they may contain private information."
        )

    actions.extend([
        "Run  python main.py --run-tests --smoke-tests  before packaging.",
        "Run  python main.py --health-check  before packaging.",
        "Run  python main.py --repair-plan  to confirm no critical issues remain.",
        "Run  python main.py --release-prep  to review this checklist again after fixes.",
    ])

    return actions


# ---------------------------------------------------------------------------
# Printers
# ---------------------------------------------------------------------------

_STATUS_ICONS = {
    "ready":          "✅ ready",
    "missing":        "❌ missing",
    "warning":        "⚠️  warning",
    "not_applicable": "➖ N/A",
}
_OVERALL_ICONS = {
    "ready_for_packaging_prep": "🟢 ready for packaging prep",
    "needs_documentation":      "🟡 needs documentation",
    "needs_tests":              "🟠 needs tests",
    "needs_setup":              "🔴 needs setup",
    "unknown":                  "❔ unknown",
}


def print_release_status_table(
    title: str,
    statuses: list[ReleasePrepStatus],
) -> None:
    """Print a clean release status table."""
    rows: dict[str, str] = {}
    for s in statuses:
        icon   = _STATUS_ICONS.get(s.status, s.status)
        detail = s.message
        if s.path:
            detail = f"{s.message}  [{s.path}]"
        rows[s.name] = f"{icon} — {detail}"
    print_config_table(title, rows)


def print_release_summary(summary: ReleasePrepSummary) -> None:
    """Print the top-level release readiness summary table."""
    icon = _OVERALL_ICONS.get(summary.overall_status, summary.overall_status)
    print_config_table(
        "Release Preparation Summary",
        {
            "Project":         summary.project_name,
            "Version":         summary.version,
            "Docs Ready":      f"{summary.docs_ready}/{summary.docs_total}",
            "Tests Ready":     f"{summary.tests_ready}/{summary.tests_total}",
            "Configs Ready":   f"{summary.configs_ready}/{summary.configs_total}",
            "Overall Status":  icon,
        },
    )


def print_release_next_actions(actions: list[str]) -> None:
    """Print a numbered list of release prep next actions."""
    if not actions:
        print_success("All release preparation items are ready.")
        return
    lines = "\n".join(f"  {i+1}. {a}" for i, a in enumerate(actions))
    print_info(f"Release Prep Next Actions\n\n{lines}")


# ---------------------------------------------------------------------------
# Main orchestrator
# ---------------------------------------------------------------------------


def run_release_prep_check() -> dict[str, Any]:
    """Run the read-only release preparation check.

    Inspects release docs, tests, configs, and runtime artifact folders.
    Does NOT build anything, run tests, or modify files.

    Returns:
        dict: JSON-friendly summary of release readiness.
    """
    safe_print_step("validation", "📦 ForgeMind Studio Release Preparation")

    doc_statuses     = collect_release_doc_statuses()
    test_statuses    = collect_release_test_statuses()
    config_statuses  = collect_release_config_statuses()
    safety_statuses  = collect_distribution_safety_statuses()

    summary = build_release_prep_summary(
        doc_statuses    = doc_statuses,
        test_statuses   = test_statuses,
        config_statuses = config_statuses,
    )
    actions = get_release_next_actions(
        summary         = summary,
        doc_statuses    = doc_statuses,
        test_statuses   = test_statuses,
        config_statuses = config_statuses,
        safety_statuses = safety_statuses,
    )

    print_release_summary(summary)
    print_release_status_table("Release Documentation",    doc_statuses)
    print_release_status_table("Test Foundation",          test_statuses)
    print_release_status_table("Config and Metadata",      config_statuses)
    print_release_status_table("Distribution Safety Review", safety_statuses)
    print_release_next_actions(actions)

    print_success("Release preparation check completed. No package was built.")
    print_warning(
        "Packaging, installer creation, release zips, and publishing "
        "are not implemented in Step 27."
    )

    return {
        "summary":      asdict(summary),
        "docs":         [asdict(s) for s in doc_statuses],
        "tests":        [asdict(s) for s in test_statuses],
        "configs":      [asdict(s) for s in config_statuses],
        "safety":       [asdict(s) for s in safety_statuses],
        "next_actions": actions,
    }


# ---------------------------------------------------------------------------
# Module entry point
# ---------------------------------------------------------------------------


def main() -> int:
    """Run the release preparation check.

    Returns:
        int: 0 on success, 1 on error.
    """
    from src.errors import format_exception_message

    try:
        run_release_prep_check()
        return 0
    except ValidationError as exc:
        print_error(format_exception_message(exc), tip="Fix the issue above and retry.")
        return 1
    except Exception as exc:  # noqa: BLE001
        print_error(format_exception_message(exc), tip="Run with --debug for details.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
