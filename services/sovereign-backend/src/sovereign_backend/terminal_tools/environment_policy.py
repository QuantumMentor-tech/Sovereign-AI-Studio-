"""
Strict environment sanitization for Step 53.
Starts from an empty environment; excludes all credentials, tokens, proxy vars,
SSH vars, and host project paths.
"""
from __future__ import annotations

import os
from pathlib import Path

ALLOWED_ENV_KEYS: frozenset[str] = frozenset({
    "PATH",
    "LANG",
    "LC_ALL",
    "PYTHONUTF8",
    "PYTHONDONTWRITEBYTECODE",
    "CI",
    "NO_COLOR",
    "TERM",
    "TMPDIR",
    "TEMP",
    "TMP",
    "HOME",
    "USERPROFILE",
})


def build_sanitized_environment(
    *,
    sandbox_home: Path,
    approved_path_dirs: list[str] | None = None,
) -> dict[str, str]:
    sandbox_home.mkdir(parents=True, exist_ok=True)
    tmp_dir = sandbox_home / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    path_val = os.pathsep.join(approved_path_dirs or [])
    if not path_val:
        path_val = os.environ.get("PATH", "")

    env: dict[str, str] = {
        "PATH": path_val,
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "PYTHONUTF8": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "CI": "true",
        "NO_COLOR": "1",
        "TERM": "dumb",
        "TMPDIR": str(tmp_dir),
        "TEMP": str(tmp_dir),
        "TMP": str(tmp_dir),
        "HOME": str(sandbox_home),
        "USERPROFILE": str(sandbox_home),
    }
    return env
