"""
Database-migration policy checks for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations


def check_migration_policy(files: list[str]) -> list[str]:
    warnings: list[str] = []
    for f in files:
        norm = f.replace("\\", "/").lower()
        if "migration_definitions/v" in norm:
            warnings.append(
                f"Migration file referenced ({f}): ensure additive contiguous version, checksum, and upgrade tests."
            )
    return warnings
