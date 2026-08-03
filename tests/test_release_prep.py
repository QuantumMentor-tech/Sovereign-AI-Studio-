"""
ForgeMind Studio — tests/test_release_prep.py

Tests for src.release_prep — read-only release preparation helpers.
Never builds a package, writes to real project dirs, or runs training.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from src.release_prep import (
    ReleasePrepStatus,
    ReleasePrepSummary,
    build_release_prep_summary,
    collect_release_config_statuses,
    collect_release_doc_statuses,
    collect_release_test_statuses,
    file_status,
    get_release_next_actions,
    make_relative_path,
)
from src.paths import PROJECT_ROOT


def test_release_prep_status_dataclass():
    """ReleasePrepStatus stores its fields."""
    s = ReleasePrepStatus(
        name="README.md", status="ready", message="Found.", path="README.md"
    )
    assert s.name == "README.md"
    assert s.status == "ready"
    assert s.path == "README.md"


def test_release_prep_summary_dataclass():
    """ReleasePrepSummary stores its fields."""
    summary = ReleasePrepSummary(
        project_name  = "ForgeMind Studio",
        version       = "0.1.0",
        docs_ready    = 8,
        docs_total    = 11,
        tests_ready   = 6,
        tests_total   = 7,
        configs_ready = 7,
        configs_total = 8,
        overall_status = "ready_for_packaging_prep",
    )
    assert summary.version == "0.1.0"
    assert summary.docs_ready == 8
    assert summary.overall_status == "ready_for_packaging_prep"


def test_make_relative_path_returns_string():
    """make_relative_path returns a POSIX string."""
    path = PROJECT_ROOT / "README.md"
    result = make_relative_path(path)
    assert isinstance(result, str)
    assert "README.md" in result
    assert "\\" not in result


def test_file_status_ready_for_existing_file(tmp_path):
    """file_status returns 'ready' when the file exists."""
    f = tmp_path / "test.txt"
    f.write_text("hello", encoding="utf-8")
    s = file_status("test.txt", f, required=True)
    assert s.status == "ready"


def test_file_status_missing_required(tmp_path):
    """file_status returns 'missing' when required file is absent."""
    missing = tmp_path / "nonexistent.md"
    s = file_status("nonexistent.md", missing, required=True)
    assert s.status == "missing"


def test_file_status_missing_optional(tmp_path):
    """file_status returns 'warning' when optional file is absent."""
    missing = tmp_path / "optional.txt"
    s = file_status("optional.txt", missing, required=False)
    assert s.status == "warning"


def test_collect_release_doc_statuses_returns_list():
    """collect_release_doc_statuses returns a non-empty list."""
    result = collect_release_doc_statuses()
    assert isinstance(result, list)
    assert len(result) > 0
    assert all(isinstance(s, ReleasePrepStatus) for s in result)


def test_collect_release_doc_statuses_has_readme():
    """Release doc statuses include README.md."""
    result = collect_release_doc_statuses()
    names = [s.name for s in result]
    assert "README.md" in names


def test_collect_release_test_statuses_returns_list():
    """collect_release_test_statuses returns a non-empty list."""
    result = collect_release_test_statuses()
    assert isinstance(result, list)
    assert len(result) > 0


def test_collect_release_config_statuses_returns_list():
    """collect_release_config_statuses returns a non-empty list."""
    result = collect_release_config_statuses()
    assert isinstance(result, list)
    assert len(result) > 0


def test_build_release_prep_summary_counts():
    """build_release_prep_summary returns correct counts."""
    doc_statuses = [
        ReleasePrepStatus("README.md",    "ready",   "Found."),
        ReleasePrepStatus("docs/X.md",    "missing", "Missing."),
    ]
    test_statuses = [
        ReleasePrepStatus("tests/conftest.py", "ready", "Found."),
    ]
    config_statuses = [
        ReleasePrepStatus("pyproject.toml", "ready", "Found."),
        ReleasePrepStatus("config/model_config.json", "ready", "Found."),
    ]
    summary = build_release_prep_summary(
        doc_statuses    = doc_statuses,
        test_statuses   = test_statuses,
        config_statuses = config_statuses,
    )
    assert summary.docs_ready == 1
    assert summary.docs_total == 2
    assert summary.tests_ready == 1
    assert summary.configs_ready == 2
    assert summary.project_name == "ForgeMind Studio"


def test_build_release_prep_summary_needs_documentation():
    """build_release_prep_summary detects missing docs."""
    doc_statuses    = [ReleasePrepStatus("X.md", "missing", "Missing.")]
    test_statuses   = [ReleasePrepStatus("conftest.py", "ready", "Found.")]
    config_statuses = [ReleasePrepStatus("pyproject.toml", "ready", "Found.")]
    summary = build_release_prep_summary(
        doc_statuses    = doc_statuses,
        test_statuses   = test_statuses,
        config_statuses = config_statuses,
    )
    assert summary.overall_status == "needs_documentation"


def test_get_release_next_actions_returns_list():
    """get_release_next_actions returns a non-empty list."""
    summary = ReleasePrepSummary(
        project_name="ForgeMind Studio", version="0.1.0",
        docs_ready=10, docs_total=11,
        tests_ready=6, tests_total=7,
        configs_ready=7, configs_total=8,
        overall_status="ready_for_packaging_prep",
    )
    actions = get_release_next_actions(
        summary         = summary,
        doc_statuses    = [],
        test_statuses   = [],
        config_statuses = [],
        safety_statuses = [],
    )
    assert isinstance(actions, list)
    # Always includes the run-tests reminder
    assert any("run-tests" in a or "smoke" in a.lower() for a in actions)


def test_release_prep_does_not_write_files():
    """Calling collect functions must not create new files."""
    import os
    before = set(os.listdir(PROJECT_ROOT))
    collect_release_doc_statuses()
    collect_release_test_statuses()
    collect_release_config_statuses()
    after = set(os.listdir(PROJECT_ROOT))
    # No new top-level files/dirs should appear
    new_items = after - before
    assert not new_items, f"Unexpected new items created: {new_items}"
