"""
Test-selection planner for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations


def derive_test_plan(files: list[str]) -> tuple[list[str], list[str]]:
    categories = {"unit", "regression"}
    profiles = ["pytest-focused"]
    for f in files:
        norm = f.replace("\\", "/").lower()
        if "migration" in norm:
            categories.add("migration")
        if "preload" in norm or "ipc" in norm or norm.endswith(".tsx"):
            categories.update({"type-check", "build", "accessibility", "visual"})
            profiles.append("desktop-vitest")
        if "routes" in norm or "shared/" in norm:
            categories.add("contract")
    return sorted(categories), profiles
