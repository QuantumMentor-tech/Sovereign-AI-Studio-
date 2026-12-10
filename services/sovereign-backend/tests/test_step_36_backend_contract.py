"""Step 36 backend contract verification."""
import inspect
import pathlib

BASE = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend"


def test_step_36_files_exist():
    expected = [
        BASE / "generation_streaming" / "__init__.py",
        BASE / "generation_streaming" / "models.py",
        BASE / "generation_streaming" / "events.py",
        BASE / "generation_streaming" / "broker.py",
        BASE / "generation_streaming" / "buffers.py",
        BASE / "generation_streaming" / "coalescing.py",
        BASE / "generation_streaming" / "coordinator.py",
        BASE / "generation_streaming" / "snapshots.py",
        BASE / "generation_streaming" / "sse.py",
        BASE / "generation_streaming" / "cancellation.py",
        BASE / "api" / "routes" / "generation_streaming.py",
        BASE / "database" / "migration_definitions" / "v0011_streaming_generation_controls.py",
    ]
    for p in expected:
        assert p.exists(), f"Missing Step 36 file: {p}"


def test_latest_version_is_11():
    from sovereign_backend.database.migrations import LATEST_VERSION
    assert LATEST_VERSION == 14  # updated in Step 42


def test_no_network_imports_in_generation_streaming():
    from sovereign_backend.generation_streaming import broker, coordinator, sse
    for mod in (broker, coordinator, sse):
        src = inspect.getsource(mod)
        assert "requests" not in src
        assert "httpx" not in src
        assert "urllib" not in src
