"""
Dependency-change policy checks for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations

_LOCKFILES = ("pnpm-lock.yaml", "uv.lock", "package-lock.json", "yarn.lock")


def check_dependency_policy(files: list[str]) -> list[str]:
    warnings: list[str] = []
    for f in files:
        norm = f.replace("\\", "/").lower()
        if any(norm.endswith(lf) for lf in _LOCKFILES):
            raise PermissionError(f"Silent lockfile modification is forbidden: {f}")
        if norm.endswith("package.json") or norm.endswith("pyproject.toml"):
            warnings.append(f"Dependency manifest touched ({f}): requires human dependency review.")
    return warnings
