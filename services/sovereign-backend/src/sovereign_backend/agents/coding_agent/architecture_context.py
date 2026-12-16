"""
Bounded architecture context map for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations

from typing import Any


def build_architecture_context(
    *,
    files_to_read: list[str],
    files_to_modify: list[str],
) -> dict[str, Any]:
    return {
        "entrypoints": ["services/sovereign-backend/src/sovereign_backend/app.py", "apps/desktop/src/main/main.ts"],
        "services": ["services/sovereign-backend"],
        "applications": ["apps/desktop"],
        "shared-contracts": ["apps/desktop/src/shared"],
        "database-layer": ["services/sovereign-backend/src/sovereign_backend/database"],
        "routes": ["services/sovereign-backend/src/sovereign_backend/api/routes"],
        "ipc-channels": ["apps/desktop/src/shared/*-ipc-channels.ts"],
        "preload-surface": ["apps/desktop/src/preload/preload.ts"],
        "selected-read-files": files_to_read[:20],
        "selected-modify-files": files_to_modify[:20],
        "protected-files": [".env*", ".git/*", "*.pem", "*.key", "pnpm-lock.yaml", "uv.lock"],
    }
