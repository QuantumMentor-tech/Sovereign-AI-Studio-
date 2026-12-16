"""
Baseline capture before proposing changes for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.agents.coding_agent.models import RepositoryBindingInput
from sovereign_backend.database.migrations import LATEST_VERSION


def capture_baseline(binding: RepositoryBindingInput) -> dict[str, Any]:
    return {
        "repository_id": binding.repository_id,
        "repository_branch": binding.repository_branch,
        "repository_head": binding.repository_head,
        "repository_status_revision": binding.repository_status_revision,
        "schema_version": LATEST_VERSION,
        "forgemind_status": "untouched",
        "build_status": "baseline-captured",
    }
