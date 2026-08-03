"""
ForgeMind Studio — tests/test_diagnostics_helpers.py

Tests for diagnostics helper dataclasses and utility functions.
Read-only. Never trains, generates, or writes real report files.
"""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

import pytest

from src.diagnostics import (
    DiagnosticStatus,
    HealthCheckResult,
    RepairSuggestion,
    build_health_report,
    build_repair_plan,
    collect_folder_statuses,
    make_json_safe,
    markdown_table,
)
from src.paths import PROJECT_ROOT


def test_diagnostic_status_dataclass():
    """DiagnosticStatus stores and exposes its fields correctly."""
    ds = DiagnosticStatus(name="test", status="ready", message="ok", path="config/")
    assert ds.name == "test"
    assert ds.status == "ready"
    assert ds.message == "ok"
    assert ds.path == "config/"


def test_health_check_result_dataclass():
    """HealthCheckResult stores its fields."""
    hcr = HealthCheckResult(
        name="config check", status="pass", severity="info",
        message="Config file found."
    )
    assert hcr.status == "pass"
    assert hcr.severity == "info"
    assert hcr.recommendation is None


def test_repair_suggestion_dataclass():
    """RepairSuggestion stores its fields."""
    rs = RepairSuggestion(
        title="Fix config", category="config", priority=20,
        severity="high", issue="Missing field.",
        why_it_matters="Blocks pipeline."
    )
    assert rs.priority == 20
    assert rs.category == "config"
    assert rs.risk_level == "low"


def test_make_json_safe_handles_path():
    """make_json_safe converts a Path to a string."""
    p = PROJECT_ROOT / "config"
    result = make_json_safe(p)
    assert isinstance(result, str)


def test_make_json_safe_handles_dataclass():
    """make_json_safe converts a dataclass to a JSON-safe dict."""
    ds = DiagnosticStatus(name="x", status="ready", message="m")
    result = make_json_safe(ds)
    assert isinstance(result, dict)
    assert result["name"] == "x"


def test_make_json_safe_handles_nested():
    """make_json_safe handles nested dicts and lists."""
    data = {"key": [Path("a/b"), 1, True, None]}
    result = make_json_safe(data)
    assert isinstance(result["key"], list)
    assert isinstance(result["key"][0], str)


def test_markdown_table_basic():
    """markdown_table generates a table with header, separator, and row."""
    result = markdown_table(["A", "B"], [[1, 2], [3, 4]])
    assert "| A |" in result
    assert "| --- |" in result or "|---|" in result or "---" in result
    assert "| 1 |" in result or "1" in result


def test_collect_folder_statuses_returns_list():
    """collect_folder_statuses returns a non-empty list of DiagnosticStatus."""
    result = collect_folder_statuses()
    assert isinstance(result, list)
    assert len(result) > 0
    assert all(isinstance(s, DiagnosticStatus) for s in result)


def test_build_health_report_counts_pass():
    """build_health_report correctly counts passing checks."""
    results = [
        HealthCheckResult(name=f"check_{i}", status="pass", severity="info",
                          message="ok")
        for i in range(3)
    ]
    report = build_health_report(results)
    assert report.passed == 3
    assert report.failed == 0
    assert report.overall_status == "healthy"


def test_build_health_report_counts_fail():
    """build_health_report correctly counts failures and sets overall status."""
    results = [
        HealthCheckResult(name="good", status="pass", severity="info", message="ok"),
        HealthCheckResult(name="bad",  status="fail", severity="high", message="broken"),
    ]
    report = build_health_report(results)
    assert report.failed == 1
    assert report.overall_status == "needs_attention"


def test_build_health_report_critical():
    """build_health_report sets 'critical' for critical failures."""
    results = [
        HealthCheckResult(name="crit", status="fail", severity="critical", message="!!!"),
    ]
    report = build_health_report(results)
    assert report.critical_failures == 1
    assert report.overall_status == "critical"


def test_build_repair_plan_no_suggestions():
    """build_repair_plan returns 'no_action_needed' for empty list."""
    from src.diagnostics import build_repair_plan
    plan = build_repair_plan([])
    assert plan.total_suggestions == 0
    assert plan.overall_repair_status == "no_action_needed"


def test_build_repair_plan_with_high_suggestion():
    """build_repair_plan returns 'repair_recommended' when high severity exists."""
    from src.diagnostics import build_repair_plan
    suggestions = [
        RepairSuggestion(
            title="Fix", category="config", priority=20, severity="high",
            issue="x", why_it_matters="y",
        )
    ]
    plan = build_repair_plan(suggestions)
    assert plan.high == 1
    assert plan.overall_repair_status == "repair_recommended"


def test_export_does_not_write_without_explicit_call():
    """Normal helper functions must not write files in reports/diagnostics/."""
    from src.diagnostics import DIAGNOSTICS_REPORTS_DIR
    before = set(DIAGNOSTICS_REPORTS_DIR.glob("*")) if DIAGNOSTICS_REPORTS_DIR.exists() else set()

    # Calling non-export helpers must not create new report files
    collect_folder_statuses()
    build_health_report([])

    after = set(DIAGNOSTICS_REPORTS_DIR.glob("*")) if DIAGNOSTICS_REPORTS_DIR.exists() else set()
    assert before == after, "Report files were created without an export command"
