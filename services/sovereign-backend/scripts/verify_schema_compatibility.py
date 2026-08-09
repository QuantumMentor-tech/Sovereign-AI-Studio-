#!/usr/bin/env python3
"""
verify_schema_compatibility.py — Step 29.
Release verification script for schema migration governance.
Checks that the migration set is consistent, checksums are valid,
and the schema state system works correctly.

Usage:
    uv run python scripts/verify_schema_compatibility.py

Exit code 0 = all checks passed.
Exit code 1 = one or more checks failed.
"""
from __future__ import annotations

import sys
import hashlib
import sqlite3
import tempfile
import pathlib
import asyncio


def _check(name: str, passed: bool, detail: str = "") -> bool:
    status = "PASS" if passed else "FAIL"
    suffix = f": {detail}" if detail else ""
    print(f"  [{status}] {name}{suffix}")
    return passed


def check_migration_versions() -> bool:
    from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
    from sovereign_backend.database.migrations import LATEST_VERSION

    versions = [m.version for m in ALL_MIGRATIONS]
    all_pass = True
    all_pass &= _check("Migration count >= 5", len(ALL_MIGRATIONS) >= 5, str(len(ALL_MIGRATIONS)))
    all_pass &= _check("Versions are unique", len(versions) == len(set(versions)))
    all_pass &= _check("Versions are consecutive", versions == list(range(1, len(versions) + 1)),
                       str(versions))
    all_pass &= _check("LATEST_VERSION matches max version", LATEST_VERSION == max(versions),
                       str(LATEST_VERSION))
    return all_pass


def check_migration_checksums() -> bool:
    from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
    all_pass = True
    for m in ALL_MIGRATIONS:
        ck = m.checksum
        valid_hex = len(ck) == 64 and all(c in "0123456789abcdef" for c in ck)
        all_pass &= _check(f"Migration v{m.version} checksum is 64-char hex", valid_hex, ck[:16] + "…")
    return all_pass


def check_migration_sql_not_mutated() -> bool:
    """Verify each migration's checksum matches its current SQL content."""
    import importlib
    modules = {
        1: "sovereign_backend.database.migration_definitions.v0001_initial",
        2: "sovereign_backend.database.migration_definitions.v0002_user_profile_preferences",
        3: "sovereign_backend.database.migration_definitions.v0003_projects_workspaces",
        4: "sovereign_backend.database.migration_definitions.v0004_asset_registry",
        5: "sovereign_backend.database.migration_definitions.v0005_migration_governance",
    }
    all_pass = True
    for version, mod_path in modules.items():
        try:
            mod = importlib.import_module(mod_path)
            sql = getattr(mod, "_SQL", None)
            if sql is None:
                all_pass &= _check(f"v{version} _SQL attribute", False, "missing")
                continue
            computed = hashlib.sha256(sql.strip().encode("utf-8")).hexdigest()
            migration = getattr(mod, f"MIGRATION_V{version:04d}", None)
            if migration is None:
                all_pass &= _check(f"v{version} MIGRATION constant", False, "missing")
                continue
            match = computed == migration.checksum
            all_pass &= _check(f"v{version} checksum matches SQL", match,
                               f"expected={migration.checksum[:12]}… got={computed[:12]}…")
        except Exception as exc:
            all_pass &= _check(f"v{version} import", False, str(exc))
    return all_pass


def check_schema_state_and_fingerprint() -> bool:
    """Verify schema state and fingerprint work on a fresh database."""
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    from sovereign_backend.database.schema_state import SchemaStateManager
    from sovereign_backend.database.schema_fingerprint import compute_fingerprint_from_db

    all_pass = True

    async def _run():
        with tempfile.TemporaryDirectory() as tmp:
            cfg = DatabaseConfig(data_dir=pathlib.Path(tmp))
            mgr = DatabaseManager(cfg)
            await mgr.initialize()

            # Status check
            a1 = mgr.status == "ready"
            _check("Manager status is ready", a1, mgr.status)

            # Schema version check
            from sovereign_backend.database.migrations import LATEST_VERSION
            a2 = mgr.schema_version == LATEST_VERSION
            _check("Schema version matches LATEST_VERSION", a2,
                   f"{mgr.schema_version} vs {LATEST_VERSION}")

            # State singleton
            state_mgr = SchemaStateManager(cfg.db_path)
            state = state_mgr.get_state()
            a3 = state is not None
            _check("Schema state singleton exists", a3)

            if state:
                a4 = state["migration_status"] == "current"
                _check("Migration status is current", a4, state["migration_status"])

                a5 = len(state["schema_fingerprint"]) == 64
                _check("Schema fingerprint is 64 chars", a5, state["schema_fingerprint"][:16] + "…")

            # Fingerprint from DB
            fp = compute_fingerprint_from_db(cfg.db_path)
            a6 = fp is not None and len(fp) == 64
            _check("compute_fingerprint_from_db works", a6)

            # Fingerprint matches state
            if state and fp:
                a7 = state["schema_fingerprint"] == fp
                _check("State fingerprint matches computed fingerprint", a7)
            else:
                a7 = False

            return all(x for x in [a1, a2, a3, a4 if state else True, a5 if state else True, a6, a7])

    return asyncio.run(_run())


def check_migration_planner() -> bool:
    """Verify planner returns current state on a fresh database."""
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    from sovereign_backend.database.migration_planner import MigrationPlanner

    all_pass = True

    async def _run():
        with tempfile.TemporaryDirectory() as tmp:
            cfg = DatabaseConfig(data_dir=pathlib.Path(tmp))
            mgr = DatabaseManager(cfg)
            await mgr.initialize()

            planner = MigrationPlanner(cfg.db_path)
            status = planner.build_schema_status()
            plan = planner.build_plan()

            r1 = plan.plan_state == "current"
            _check("Plan state is current", r1, plan.plan_state)

            r2 = len(plan.pending_migrations) == 0
            _check("No pending migrations", r2, str(len(plan.pending_migrations)))

            r3 = status.schema_compatible is True
            _check("Schema compatible is True", r3)

            r4 = status.migration_status == "current"
            _check("Migration status is current", r4, status.migration_status)

            r5 = status.current_schema_version >= 5
            _check("Current schema version >= 5", r5, str(status.current_schema_version))

            return all([r1, r2, r3, r4, r5])

    return asyncio.run(_run())


def check_migration_runner_no_op() -> bool:
    """Verify runner returns 0 when no migrations are pending."""
    import asyncio
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    from sovereign_backend.database.migration_runner import MigrationRunner

    async def _run():
        with tempfile.TemporaryDirectory() as tmp:
            cfg = DatabaseConfig(data_dir=pathlib.Path(tmp))
            mgr = DatabaseManager(cfg)
            await mgr.initialize()

            lock = asyncio.Lock()
            runner = MigrationRunner(cfg.db_path, lock)
            applied = await runner.apply_pending(auto_apply=True)
            r1 = applied == 0
            _check("MigrationRunner returns 0 when current", r1, str(applied))
            return r1

    return asyncio.run(_run())


def main() -> int:
    print("Schema compatibility verification — Step 29")
    print("=" * 50)

    checks = [
        ("Migration versions", check_migration_versions),
        ("Migration checksums", check_migration_checksums),
        ("Migration SQL not mutated", check_migration_sql_not_mutated),
        ("Schema state and fingerprint", check_schema_state_and_fingerprint),
        ("Migration planner", check_migration_planner),
        ("Migration runner no-op", check_migration_runner_no_op),
    ]

    all_passed = True
    for title, fn in checks:
        print(f"\n{title}:")
        try:
            result = fn()
            all_passed = all_passed and result
        except Exception as exc:
            print(f"  [FAIL] Exception: {exc}")
            all_passed = False

    print("\n" + "=" * 50)
    if all_passed:
        print("All checks PASSED. Schema governance is release-ready.")
        return 0
    else:
        print("One or more checks FAILED. Review above.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
