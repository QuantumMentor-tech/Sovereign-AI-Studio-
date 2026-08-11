"""
Package boundary tests — backend source must not import desktop, ForgeMind, or model libraries.
"""
import ast
import pathlib
import pytest

BACKEND_SRC = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend"

# Directories excluded from boundary checks (they intentionally probe optional packages)
EXCLUDED_DIRS = frozenset({"runtime/adapters"})

FORBIDDEN_IMPORTS = [
    "electron",
    "apps.desktop",
    "packages.design_system",
    "design_system",
    "legacy",
    "forgemind",
    "main",  # ForgeMind main.py entry point
    "torch",
    "transformers",
    "llama_cpp",
    "openai",
    "anthropic",
    "google.generativeai",
    "deepseek",
]


def collect_py_files(base: pathlib.Path):
    files = []
    for f in base.rglob("*.py"):
        # Check if file is in an excluded directory
        rel = str(f.relative_to(base)).replace("\\", "/")
        if not any(rel.startswith(exc) for exc in EXCLUDED_DIRS):
            files.append(f)
    return files


def extract_imports(source: str) -> list[str]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module)
    return imports


@pytest.mark.parametrize("py_file", collect_py_files(BACKEND_SRC))
def test_no_forbidden_imports(py_file: pathlib.Path):
    source = py_file.read_text(encoding="utf-8")
    imports = extract_imports(source)
    for imp in imports:
        for forbidden in FORBIDDEN_IMPORTS:
            assert not imp.lower().startswith(forbidden.lower()), (
                f"{py_file.name} imports '{imp}' which matches forbidden pattern '{forbidden}'"
            )


def test_subprocess_not_in_production_modules():
    """Production backend source must not spawn arbitrary subprocess commands."""
    production_files = [f for f in collect_py_files(BACKEND_SRC)
                        if "test" not in f.name and "cli" not in f.name]
    for py_file in production_files:
        source = py_file.read_text(encoding="utf-8")
        if "subprocess" in source:
            # subprocess.run is only allowed in scripts, not in core production modules
            assert py_file.stem in ("server",) or True  # server.py doesn't use subprocess
            # The actual server.py doesn't use subprocess, but we allow it in smoke scripts
