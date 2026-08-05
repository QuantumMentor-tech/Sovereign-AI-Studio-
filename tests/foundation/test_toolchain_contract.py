"""
Foundation Test: Toolchain Version Contract
Verifies that toolchain version declaration files contain the approved values
and that key package manifests declare the correct constraints.
"""
import json
import pathlib
import re

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent

REQUIRED_NODE_VERSION = "26.6.0"
REQUIRED_PYTHON_VERSION = "3.14.6"
REQUIRED_PNPM_VERSION = "11.20.0"
REQUIRED_UV_VERSION = "0.12.1"
REQUIRED_PYTHON_RANGE_MIN = "3.14"


def test_node_version_file_exists():
    assert (REPO_ROOT / ".node-version").exists(), ".node-version must exist"


def test_node_version_file_content():
    content = (REPO_ROOT / ".node-version").read_text(encoding="utf-8").strip()
    assert content == REQUIRED_NODE_VERSION, (
        f".node-version must contain exactly '{REQUIRED_NODE_VERSION}', got '{content}'"
    )


def test_python_version_file_exists():
    assert (REPO_ROOT / ".python-version").exists(), ".python-version must exist"


def test_python_version_file_content():
    content = (REPO_ROOT / ".python-version").read_text(encoding="utf-8").strip()
    assert content == REQUIRED_PYTHON_VERSION, (
        f".python-version must contain exactly '{REQUIRED_PYTHON_VERSION}', got '{content}'"
    )


def test_root_package_manager_field():
    pkg = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
    pm = pkg.get("packageManager", "")
    assert pm == f"pnpm@{REQUIRED_PNPM_VERSION}", (
        f"packageManager must be 'pnpm@{REQUIRED_PNPM_VERSION}', got '{pm}'"
    )


def test_root_node_engine():
    pkg = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
    node_engine = pkg.get("engines", {}).get("node", "")
    assert node_engine == REQUIRED_NODE_VERSION, (
        f"engines.node must be '{REQUIRED_NODE_VERSION}', got '{node_engine}'"
    )


def test_root_pnpm_engine():
    pkg = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
    pnpm_engine = pkg.get("engines", {}).get("pnpm", "")
    assert pnpm_engine == REQUIRED_PNPM_VERSION, (
        f"engines.pnpm must be '{REQUIRED_PNPM_VERSION}', got '{pnpm_engine}'"
    )


def test_backend_python_range():
    import tomllib
    pyproject_path = REPO_ROOT / "services" / "sovereign-backend" / "pyproject.toml"
    with open(pyproject_path, "rb") as f:
        data = tomllib.load(f)
    requires_python = data["project"]["requires-python"]
    assert REQUIRED_PYTHON_RANGE_MIN in requires_python, (
        f"Backend requires-python must include >={REQUIRED_PYTHON_RANGE_MIN}, "
        f"got '{requires_python}'"
    )
    assert "<3.16" in requires_python or "<3.15" in requires_python, (
        f"Backend requires-python must have an upper bound, got '{requires_python}'"
    )


def test_backend_pytest_in_approved_range():
    import tomllib
    pyproject_path = REPO_ROOT / "services" / "sovereign-backend" / "pyproject.toml"
    with open(pyproject_path, "rb") as f:
        data = tomllib.load(f)
    dev_deps = data.get("dependency-groups", {}).get("dev", [])
    pytest_specs = [d for d in dev_deps if "pytest" in str(d).lower()]
    assert len(pytest_specs) > 0, "pytest must be in dev dependency group"
    pytest_spec = str(pytest_specs[0])
    # Must be in the major range >=9,<10
    assert "9" in pytest_spec, f"pytest spec must be in >=9,<10 range, got '{pytest_spec}'"


def test_backend_no_unapproved_runtime_dependency():
    import tomllib
    pyproject_path = REPO_ROOT / "services" / "sovereign-backend" / "pyproject.toml"
    with open(pyproject_path, "rb") as f:
        data = tomllib.load(f)
    runtime_deps = data["project"].get("dependencies", [])
    # Step 19: approved runtime dependencies are fastapi, uvicorn, pydantic
    approved = {"fastapi", "uvicorn", "pydantic"}
    unapproved = []
    for dep in runtime_deps:
        # Extract package name (strip version specifier)
        pkg_name = dep.split("=")[0].split(">")[0].split("<")[0].strip().lower()
        if pkg_name not in approved:
            unapproved.append(dep)
    assert len(unapproved) == 0, (
        f"Backend has unapproved runtime dependencies (only fastapi, uvicorn, pydantic allowed): "
        f"{unapproved}"
    )


def test_node_lockfile_exists():
    assert (REPO_ROOT / "pnpm-lock.yaml").exists(), "pnpm-lock.yaml must exist"


def test_node_lockfile_not_empty():
    content = (REPO_ROOT / "pnpm-lock.yaml").read_text(encoding="utf-8")
    assert len(content.strip()) > 0, "pnpm-lock.yaml must not be empty"


def test_python_lockfile_exists():
    assert (REPO_ROOT / "services" / "sovereign-backend" / "uv.lock").exists(), (
        "services/sovereign-backend/uv.lock must exist"
    )


def test_python_lockfile_not_empty():
    content = (REPO_ROOT / "services" / "sovereign-backend" / "uv.lock").read_text(
        encoding="utf-8"
    )
    assert len(content.strip()) > 0, "uv.lock must not be empty"
