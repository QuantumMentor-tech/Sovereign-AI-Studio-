"""
Sanitized Git process environment for Step 54.
Excludes SSH agent, credential managers, global/system Git configs, and proxy vars.
"""
from __future__ import annotations

import os
from pathlib import Path


def build_sanitized_git_env(*, git_temp_home: Path) -> dict[str, str]:
    git_temp_home.mkdir(parents=True, exist_ok=True)
    return {
        "PATH": os.environ.get("PATH", ""),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_TERMINAL_PROMPT": "0",
        "GCM_INTERACTIVE": "Never",
        "GIT_ASKPASS": "",
        "SSH_ASKPASS": "",
        "GIT_SSH_COMMAND": "false",
        "HOME": str(git_temp_home),
        "USERPROFILE": str(git_temp_home),
        "LC_ALL": "C",
        "LANG": "C",
    }
