"""Tests for the static task registry."""
import asyncio
import pytest
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.tasks.definitions import TaskDefinition
from sovereign_backend.tasks.catalog import build_production_registry


async def _noop(params):
    return {"ok": True}


def make_def(task_type="test.task", version="1.0"):
    return TaskDefinition(
        task_type=task_type, task_version=version,
        display_name="Test", description="Test task",
        timeout_seconds=10, handler=_noop,
    )


def test_register_and_resolve():
    r = TaskRegistry()
    r.register(make_def())
    td = r.resolve("test.task", "1.0")
    assert td is not None
    assert td.task_type == "test.task"


def test_duplicate_rejected():
    r = TaskRegistry()
    r.register(make_def())
    with pytest.raises(ValueError, match="Duplicate"):
        r.register(make_def())


def test_missing_task_returns_none():
    r = TaskRegistry()
    assert r.resolve("missing.task", "1.0") is None


def test_catalog_excludes_handler():
    r = TaskRegistry()
    r.register(make_def())
    catalog = r.get_catalog()
    assert len(catalog) == 1
    entry = catalog[0]
    assert "handler" not in entry
    assert "task_type" in entry
    assert "display_name" in entry


def test_production_registry_has_four_tasks():
    r = build_production_registry()
    assert r.count == 6  # updated in Step 43  # updated in Step 35
    assert r.resolve("diagnostics.backend-self-check", "1.0") is not None


def test_production_catalog_safe_fields():
    r = build_production_registry()
    catalog = r.get_catalog()
    entry = catalog[0]
    assert entry["task_type"] == "diagnostics.backend-self-check"
    assert "handler" not in entry
    assert "display_name" in entry
    assert "timeout_seconds" in entry


def test_disabled_task_excluded_from_catalog():
    r = TaskRegistry()
    r.register(TaskDefinition(
        task_type="test.disabled", task_version="1.0",
        display_name="Disabled", description="",
        timeout_seconds=5, handler=_noop, enabled=False,
    ))
    assert r.get_catalog() == []
