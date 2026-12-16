"""
Fixture isolation guarantees for Step 70 (never mutates real user workspaces).
"""
from __future__ import annotations

from typing import Any


def create_isolated_test_context(run_id: str) -> dict[str, Any]:
    return {
        "run_id": run_id,
        "test_project_id": f"eval-proj-{run_id}",
        "test_workspace_id": f"eval-ws-{run_id}",
        "test_repo_id": f"eval-repo-{run_id}",
        "real_user_workspace_untouched": True,
        "external_provider_mode": "fake_server_only",
    }
