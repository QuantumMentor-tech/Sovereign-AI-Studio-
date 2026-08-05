#!/usr/bin/env python
"""
Backend verification script.
Runs checks to verify the backend package and tests are in good shape.
Does not mutate source files. Exits nonzero on failure.
"""
from __future__ import annotations

import ast
import importlib
import os
import pathlib
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).parent.parent.parent.parent
BACKEND_ROOT = pathlib.Path(__file__).parent.parent
BACKEND_SRC = BACKEND_ROOT / "src" / "sovereign_backend"
PYTHON = sys.executable

checks_passed = []
checks_failed = []


def check(name: str, passed: bool, detail: str = "") -> None:
    status = "PASS" if passed else "FAIL"
    print(f"  [{status}] {name}" + (f": {detail}" if detail else ""))
    (checks_passed if passed else checks_failed).append(name)


# --- Package import ----------------------------------------------------------
try:
    importlib.import_module("sovereign_backend")
    check("Package import", True)
except Exception as exc:
    check("Package import", False, str(exc))

# --- Python compilation ------------------------------------------------------
result = subprocess.run(
    [PYTHON, "-m", "compileall", str(BACKEND_SRC), "-q"],
    capture_output=True, text=True,
)
check("Python compilation", result.returncode == 0, result.stderr[:100] if result.stderr else "ok")

# --- Configuration default loopback ------------------------------------------
try:
    from sovereign_backend.constants import DEFAULT_HOST, DEFAULT_PORT
    check("Loopback-only default host", DEFAULT_HOST == "127.0.0.1", DEFAULT_HOST)
    check("Ephemeral-port default", DEFAULT_PORT == 0, str(DEFAULT_PORT))
except Exception as exc:
    check("Configuration defaults", False, str(exc))

# --- API docs disabled by default --------------------------------------------
try:
    from pydantic import SecretStr
    from sovereign_backend.config import BackendSettings
    from sovereign_backend.app import create_app
    s = BackendSettings(host="127.0.0.1", port=0, auth_token=SecretStr("a" * 32))
    app = create_app(s)
    check("API docs disabled by default", app.docs_url is None, str(app.docs_url))
    check("OpenAPI disabled by default", app.openapi_url is None, str(app.openapi_url))
except Exception as exc:
    check("App factory", False, str(exc))

# --- Authentication required -------------------------------------------------
try:
    from sovereign_backend.security import authentication
    import inspect
    src = inspect.getsource(authentication)
    check("compare_digest used", "compare_digest" in src)
    check("Token not printed", "print(token" not in src.lower())
except Exception as exc:
    check("Authentication module", False, str(exc))

# --- No forbidden imports in source ------------------------------------------
FORBIDDEN = ["electron", "apps.desktop", "design_system", "forgemind", "torch", "openai"]
violations = []
for py_file in BACKEND_SRC.rglob("*.py"):
    source = py_file.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    for f in FORBIDDEN:
                        if alias.name.lower().startswith(f):
                            violations.append(f"{py_file.name}:{alias.name}")
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    for f in FORBIDDEN:
                        if node.module.lower().startswith(f):
                            violations.append(f"{py_file.name}:{node.module}")
    except SyntaxError:
        pass
check("No forbidden imports", len(violations) == 0, str(violations) if violations else "")

# --- CLI version command -----------------------------------------------------
result = subprocess.run([PYTHON, "-m", "sovereign_backend", "version"], capture_output=True, text=True)
check("CLI version command", result.returncode == 0, result.stdout.strip()[:50])
check("No token in version output", "token" not in result.stdout.lower())

# --- CLI doctor command (needs token) ----------------------------------------
env = dict(os.environ)
env["SOVEREIGN_BACKEND_AUTH_TOKEN"] = "verify-script-token-for-testing-xxxxx"
result = subprocess.run([PYTHON, "-m", "sovereign_backend", "doctor"], capture_output=True, text=True, env=env)
check("CLI doctor command (with token)", result.returncode == 0, "all checks passed" if result.returncode == 0 else result.stdout[-100:])

# Summary
print()
total = len(checks_passed) + len(checks_failed)
print(f"Verification: {len(checks_passed)}/{total} checks passed")
if checks_failed:
    print(f"FAILED: {checks_failed}", file=sys.stderr)
    sys.exit(1)
else:
    print("All backend verification checks passed.")
    sys.exit(0)
