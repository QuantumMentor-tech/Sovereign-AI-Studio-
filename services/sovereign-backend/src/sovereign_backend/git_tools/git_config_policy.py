"""
Fixed Git configuration isolation overrides for Step 54.
Disables credential helpers, hooks, GPG signing, fsmonitor, external diffs, and pagers.
"""
from __future__ import annotations

from pathlib import Path


def build_isolated_git_config_args(*, empty_hooks_dir: Path) -> list[str]:
    empty_hooks_dir.mkdir(parents=True, exist_ok=True)
    return [
        "-c", "credential.helper=",
        "-c", f"core.hooksPath={empty_hooks_dir}",
        "-c", "commit.gpgSign=false",
        "-c", "tag.gpgSign=false",
        "-c", "core.fsmonitor=false",
        "-c", "diff.external=",
        "-c", "core.pager=cat",
        "-c", "pager.branch=false",
        "-c", "pager.log=false",
        "-c", "pager.diff=false",
    ]
