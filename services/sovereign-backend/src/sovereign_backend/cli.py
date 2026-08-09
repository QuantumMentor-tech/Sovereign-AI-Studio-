"""
Backend CLI using argparse.
Approved commands: serve, doctor, version, print-config.
The auth token is never accepted as a CLI argument.
"""
from __future__ import annotations

import argparse
import sys


def _cmd_serve(args: argparse.Namespace) -> int:
    """Load settings and start the server."""
    try:
        from sovereign_backend.config import load_settings
        settings = load_settings()
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1

    from sovereign_backend.server import run_server
    run_server(settings)
    return 0


def _cmd_doctor(args: argparse.Namespace) -> int:
    """Run diagnostic checks and report results."""
    import importlib
    import socket

    checks: list[tuple[str, bool, str]] = []

    # Python version
    import sys as _sys
    py_ver = _sys.version_info
    py_ok = py_ver >= (3, 14)
    checks.append(("Python >= 3.14", py_ok, _sys.version.split()[0]))

    # Package imports
    for pkg in ("fastapi", "uvicorn", "pydantic"):
        try:
            importlib.import_module(pkg)
            checks.append((f"Import {pkg}", True, "ok"))
        except ImportError as exc:
            checks.append((f"Import {pkg}", False, str(exc)))

    # Loopback socket bind
    sock_ok = False
    sock_port = 0
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("127.0.0.1", 0))
        _, sock_port = s.getsockname()
        s.close()
        sock_ok = True
    except OSError as exc:
        checks.append(("Loopback socket bind", False, str(exc)))
    if sock_ok:
        checks.append(("Loopback socket bind", True, f"ephemeral port {sock_port}"))
        checks.append(("Ephemeral port assignment", True, str(sock_port)))

    # Configuration / token
    import os
    token_raw = os.environ.get("SOVEREIGN_BACKEND_AUTH_TOKEN", "")
    token_present = len(token_raw) >= 32
    checks.append((
        "Auth token (SOVEREIGN_BACKEND_AUTH_TOKEN)",
        token_present,
        "present" if token_present else "MISSING or too short",
    ))

    # Config validity
    if token_present:
        try:
            from sovereign_backend.config import load_settings
            settings = load_settings()
            checks.append(("Configuration valid", True, f"host={settings.host} port={settings.port}"))
            checks.append(("API docs policy", not settings.enable_api_docs, f"enabled={settings.enable_api_docs}"))
            checks.append(("Request size limit", True, f"{settings.max_request_bytes} bytes"))
        except Exception as exc:
            checks.append(("Configuration valid", False, str(exc)))

    # Protocol versions
    from sovereign_backend.version import API_PROTOCOL_VERSION, STARTUP_PROTOCOL_VERSION
    checks.append(("Startup protocol version", True, STARTUP_PROTOCOL_VERSION))
    checks.append(("API protocol version", True, API_PROTOCOL_VERSION))

    # Print results
    all_pass = True
    for name, passed, detail in checks:
        status = "PASS" if passed else "FAIL"
        if not passed:
            all_pass = False
        print(f"  [{status}] {name}: {detail}")

    if not all_pass:
        print("\nDoctor: one or more checks failed.", file=sys.stderr)
        return 1

    print("\nDoctor: all checks passed.")
    return 0


def _cmd_version(args: argparse.Namespace) -> int:
    """Print version information."""
    from sovereign_backend.version import API_PROTOCOL_VERSION, BACKEND_VERSION, STARTUP_PROTOCOL_VERSION
    import sys as _sys
    print(f"Backend version:           {BACKEND_VERSION}")
    print(f"API protocol version:      {API_PROTOCOL_VERSION}")
    print(f"Startup protocol version:  {STARTUP_PROTOCOL_VERSION}")
    print(f"Python version:            {_sys.version.split()[0]}")
    return 0


def _cmd_print_config(args: argparse.Namespace) -> int:
    """Print effective configuration with secrets redacted."""
    try:
        from sovereign_backend.config import load_settings
        settings = load_settings()
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1

    print(f"host:                    {settings.host}")
    print(f"port:                    {settings.port}")
    print(f"auth_token:              [configured]")  # never print value
    print(f"log_level:               {settings.log_level}")
    print(f"enable_api_docs:         {settings.enable_api_docs}")
    print(f"max_request_bytes:       {settings.max_request_bytes}")
    print(f"startup_timeout_seconds: {settings.startup_timeout_seconds}")
    print(f"shutdown_timeout_seconds:{settings.shutdown_timeout_seconds}")
    return 0


def _cmd_database_status(args: argparse.Namespace) -> int:
    """Show database status — no path displayed."""
    try:
        from sovereign_backend.database.config import get_database_config
        db_config = get_database_config()
    except ValueError as exc:
        print(f"Database not configured: {exc}", file=sys.stderr)
        print("  Database:        not configured")
        return 0

    from sovereign_backend.database.migrations import MigrationEngine, LATEST_VERSION
    engine = MigrationEngine(db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms)

    if not db_config.db_path.exists():
        print("  Database:        not yet created (will bootstrap on next service start)")
        return 0

    try:
        state = engine.get_state()
        print(f"  Database:        configured")
        print(f"  Schema version:  {state.schema_version}")
        print(f"  Latest version:  {LATEST_VERSION}")
        print(f"  Status:          {'current' if state.is_current else 'migration required'}")
    except Exception as exc:
        print(f"  Database:        error reading state: {type(exc).__name__}", file=sys.stderr)
        return 1
    return 0


def _cmd_database_plan(args: argparse.Namespace) -> int:
    """Show migration plan — read-only."""
    try:
        from sovereign_backend.database.config import get_database_config
        db_config = get_database_config()
    except ValueError as exc:
        print(f"Database not configured: {exc}", file=sys.stderr)
        return 1

    if not db_config.db_path.exists():
        print("  Database does not exist yet (will bootstrap on service start).")
        return 0

    from sovereign_backend.database.migration_planner import MigrationPlanner
    planner = MigrationPlanner(db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms)
    status = planner.build_schema_status()
    plan = planner.build_plan(auto_apply=False, verified_backup_available=False)

    print(f"  Plan state:          {plan.plan_state}")
    print(f"  Current version:     {status.current_schema_version}")
    print(f"  Latest version:      {status.latest_supported_schema_version}")
    print(f"  Minimum version:     {status.minimum_supported_schema_version}")
    print(f"  Migration status:    {status.migration_status}")
    print(f"  Fingerprint:         {status.schema_fingerprint_short}…")
    print(f"  Pending migrations:  {len(plan.pending_migrations)}")
    for m in plan.pending_migrations:
        print(f"    v{m.version}: {m.name} [{m.risk_classification}]" +
              (" *** BACKUP REQUIRED ***" if m.requires_backup else ""))
    if plan.blocking_reasons:
        for r in plan.blocking_reasons:
            print(f"  Blocked: {r}")
    return 0


def _cmd_database_migrate(args: argparse.Namespace) -> int:
    """Apply pending migrations. Requires SOVEREIGN_BACKEND_DATA_DIR."""
    dry_run = getattr(args, "dry_run", False)
    try:
        from sovereign_backend.database.config import get_database_config
        db_config = get_database_config()
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1

    if not db_config.db_path.exists():
        print("Database does not exist. Bootstrap will occur on service start.", file=sys.stderr)
        return 1

    from sovereign_backend.database.migration_planner import MigrationPlanner
    from sovereign_backend.database.migrations import MigrationError, LATEST_VERSION
    planner = MigrationPlanner(db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms)
    plan = planner.build_plan(auto_apply=True, verified_backup_available=False)

    if dry_run or getattr(args, 'dry_run', False):
        print(f"  Dry run — no changes will be made.")
        print(f"  Plan state:          {plan.plan_state}")
        print(f"  Current version:     {plan.current_schema_version}")
        print(f"  Target version:      {plan.target_schema_version}")
        print(f"  Pending migrations:  {len(plan.pending_migrations)}")
        for m in plan.pending_migrations:
            print(f"    v{m.version}: {m.name} [{m.risk_classification}]" +
                  (" (backup required)" if m.requires_backup else ""))
        if plan.blocking_reasons:
            for r in plan.blocking_reasons:
                print(f"  Blocked: {r}")
        return 0

    if plan.plan_state == "current":
        from sovereign_backend.database.migrations import LATEST_VERSION
        print(f"Migration complete. Schema version: {LATEST_VERSION}")
        return 0

    if plan.blocking_reasons:
        for r in plan.blocking_reasons:
            print(f"Blocked: {r}", file=sys.stderr)
        return 1

    import asyncio
    from sovereign_backend.database.migration_runner import MigrationRunner, MigrationRunnerError

    async def _run_migrate():
        lock = asyncio.Lock()
        runner = MigrationRunner(db_config.db_path, lock, db_config.busy_timeout_ms)
        return await runner.apply_pending(auto_apply=True, verified_backup_available=False)

    try:
        applied = asyncio.run(_run_migrate())
        from sovereign_backend.database.migrations import LATEST_VERSION
        print(f"Migration complete. Applied {applied} migration(s). Schema version: {LATEST_VERSION}")
        return 0
    except MigrationRunnerError as exc:
        print(f"Migration error: {exc.safe_message}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Migration failed: {type(exc).__name__}", file=sys.stderr)
        return 1


def _cmd_database_verify(args: argparse.Namespace) -> int:
    """Run full PRAGMA integrity_check. Safe output only — no path displayed."""
    try:
        from sovereign_backend.database.config import get_database_config
        db_config = get_database_config()
    except ValueError as exc:
        print(f"Database not configured: {exc}", file=sys.stderr)
        return 1

    if not db_config.db_path.exists():
        print("Database does not exist.", file=sys.stderr)
        return 1

    from sovereign_backend.database.manager import DatabaseManager
    mgr = DatabaseManager(db_config)
    result = mgr.full_integrity_check()
    if result == "ok":
        print("Integrity check: passed")
        return 0
    else:
        print(f"Integrity check: FAILED — {result}", file=sys.stderr)
        return 1


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="sovereign-backend",
        description="Sovereign AI Studio backend service CLI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # serve
    serve_p = sub.add_parser("serve", help="Start the backend service")
    serve_p.set_defaults(func=_cmd_serve)

    # doctor
    doctor_p = sub.add_parser("doctor", help="Run diagnostic checks")
    doctor_p.set_defaults(func=_cmd_doctor)

    # version
    version_p = sub.add_parser("version", help="Print version information")
    version_p.set_defaults(func=_cmd_version)

    # print-config
    config_p = sub.add_parser("print-config", help="Print redacted effective configuration")
    config_p.set_defaults(func=_cmd_print_config)

    # NOTE: --auth-token, --api-key, --password are intentionally absent

    # database
    db_p = sub.add_parser("database", help="Database management commands")
    db_sub = db_p.add_subparsers(dest="db_command", required=True)
    db_status_p = db_sub.add_parser("status", help="Show database status")
    db_status_p.set_defaults(func=_cmd_database_status)
    db_migrate_p = db_sub.add_parser("migrate", help="Apply pending migrations (requires data dir)")
    db_migrate_p.add_argument("--dry-run", action="store_true", default=False, help="Show what would happen without applying")
    db_migrate_p.set_defaults(func=_cmd_database_migrate)
    db_verify_p = db_sub.add_parser("verify", help="Run full database integrity check")
    db_verify_p.set_defaults(func=_cmd_database_verify)
    db_plan_p = db_sub.add_parser("plan", help="Show migration plan (read-only)")
    db_plan_p.set_defaults(func=_cmd_database_plan)

    args = parser.parse_args()
    exit_code = args.func(args)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
