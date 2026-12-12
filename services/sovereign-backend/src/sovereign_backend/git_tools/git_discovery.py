"""
Trusted Git executable discovery and version probing for Step 54.
Never exposes executable path to renderer; blocks workspace executable shadowing.
"""
from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class GitExecutableInfo:
    available: bool
    version: str | None
    compatibility_state: str
    safe_warning: str | None
    _private_path: Path | None = None

    def to_sanitized_dict(self) -> dict[str, object]:
        return {
            "git_available": self.available,
            "git_version": self.version,
            "compatibility_state": self.compatibility_state,
            "safe_warning": self.safe_warning,
        }


def discover_trusted_git(*, workspace_root_path: Path | None = None) -> GitExecutableInfo:
    found = shutil.which("git")
    if not found:
        return GitExecutableInfo(
            available=False,
            version=None,
            compatibility_state="unavailable",
            safe_warning="Git executable not found on system PATH.",
            _private_path=None,
        )
    resolved = Path(found).resolve()
    if workspace_root_path is not None:
        ws_canon = workspace_root_path.resolve()
        if ws_canon in resolved.parents:
            return GitExecutableInfo(
                available=False,
                version=None,
                compatibility_state="blocked",
                safe_warning="Workspace Git executable shadowing rejected.",
                _private_path=None,
            )
    try:
        proc = subprocess.run(
            [str(resolved), "--version"],
            capture_output=True,
            text=True,
            timeout=5,
            shell=False,
            check=False,
        )
        ver_str = (proc.stdout or "").strip()
        if proc.returncode != 0 or not ver_str.startswith("git version"):
            return GitExecutableInfo(
                available=False,
                version=None,
                compatibility_state="invalid",
                safe_warning="Git version probe failed.",
                _private_path=None,
            )
        version_num = ver_str.replace("git version", "").strip().split()[0]
        return GitExecutableInfo(
            available=True,
            version=version_num,
            compatibility_state="compatible",
            safe_warning=None,
            _private_path=resolved,
        )
    except Exception:
        return GitExecutableInfo(
            available=False,
            version=None,
            compatibility_state="unavailable",
            safe_warning="Git version probe errored.",
            _private_path=None,
        )
