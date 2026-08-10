"""Verify job system makes no external network calls."""
import ast
import pathlib
import pytest
import re

BACKEND_SRC = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend"
FORBIDDEN_PATTERNS = [
    re.compile(r"https?://(?!127\.0\.0\.1)"),
    re.compile(r"requests\."),
    re.compile(r"httpx\."),
    re.compile(r"urllib\.request"),
]


def collect_job_and_task_files():
    dirs = [BACKEND_SRC / "jobs", BACKEND_SRC / "tasks"]
    files = []
    for d in dirs:
        if d.exists():
            files.extend(d.rglob("*.py"))
    return files


@pytest.mark.parametrize("py_file", collect_job_and_task_files())
def test_no_external_network(py_file):
    source = py_file.read_text(encoding="utf-8")
    for pattern in FORBIDDEN_PATTERNS:
        matches = pattern.findall(source)
        assert not matches, f"{py_file.name} has forbidden pattern: {matches}"


def test_step_22_backend_contract():
    """Verify the production task count and job system files exist."""
    assert (BACKEND_SRC / "tasks" / "catalog.py").exists()
    assert (BACKEND_SRC / "jobs" / "manager.py").exists()
    assert (BACKEND_SRC / "jobs" / "worker_pool.py").exists()

    from sovereign_backend.tasks.catalog import build_production_registry
    r = build_production_registry()
    assert r.count >= 1  # updated in Step 32
