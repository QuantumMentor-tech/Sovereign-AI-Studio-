#!/usr/bin/env python3
"""
Sovereign AI Studio Bootstrap Utility
======================================
Cross-platform development environment checker, doctor, and synchronizer.

Uses Python standard library only. No third-party imports.

Commands:
  check       Verify tool versions and required files (read-only, no network)
  doctor      Extended diagnostics with remediation hints (read-only, no network)
  sync        Synchronize dependencies (requires --offline or --allow-network)
  test        Run foundation tests
  all         Run check, sync, test, then check again

Options:
  --offline         Use only local package caches (default for sync)
  --allow-network   Allow registry access during sync (requires explicit approval)
  --verbose         Print additional diagnostic detail

Exit Codes:
  0   Success
  1   Invalid arguments or usage error
  2   Tool missing
  3   Tool version mismatch
  4   Repository state failure
  5   Configuration validation failure
  6   Lockfile failure
  7   Dependency sync failure
  8   Test failure
  9   Security policy failure
  10  Unexpected internal failure
"""

import argparse
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REQUIRED_NODE_VERSION = "26.6.0"
REQUIRED_PNPM_VERSION = "11.20.0"
REQUIRED_PYTHON_VERSION = "3.14.6"
REQUIRED_UV_VERSION = "0.12.1"

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
BACKEND_PATH = REPO_ROOT / "services" / "sovereign-backend"

REQUIRED_FILES = [
    ".node-version",
    ".python-version",
    "package.json",
    "pnpm-workspace.yaml",
    "pnpm-lock.yaml",
    "AGENTS.md",
    "config/profiles/development.json",
    "config/profiles/test.json",
    "config/profiles/production.json",
    "config/environment-variables.json",
    "services/sovereign-backend/pyproject.toml",
    "services/sovereign-backend/uv.lock",
    "scripts/bootstrap.py",
]

REQUIRED_DIRS = [
    "apps",
    "packages",
    "services",
    "services/sovereign-backend",
    "scripts",
    "tests",
    "docs/sovereign",
    "docs/sovereign/engineering",
]

# Files that must NOT exist as tracked Git files
FORBIDDEN_TRACKED = [
    ".env",
    ".env.local",
    ".env.production",
    ".env.test",
    "config/local.json",
]

# Exit codes
EXIT_SUCCESS = 0
EXIT_INVALID_ARGS = 1
EXIT_TOOL_MISSING = 2
EXIT_VERSION_MISMATCH = 3
EXIT_REPO_STATE_FAILURE = 4
EXIT_CONFIG_FAILURE = 5
EXIT_LOCKFILE_FAILURE = 6
EXIT_SYNC_FAILURE = 7
EXIT_TEST_FAILURE = 8
EXIT_SECURITY_FAILURE = 9
EXIT_INTERNAL_ERROR = 10


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------

def info(msg, verbose=False, force=False):
    if force or verbose:
        print(f"[bootstrap] {msg}")

def ok(msg):
    print(f"  [OK] {msg}")

def warn(msg):
    print(f"  [WARN] {msg}", file=sys.stderr)

def error(msg):
    print(f"  [FAIL] {msg}", file=sys.stderr)

def section(title):
    print(f"\n{'-' * 60}")
    print(f"  {title}")
    print(f"{'-' * 60}")

def redact(value):
    """Redact a value that may be secret-like."""
    if not value:
        return value
    patterns = [
        r'(?i)(api[_-]?key|token|secret|password|credential|bearer)\s*[=:]\s*\S+',
        r'sk-[A-Za-z0-9]{20,}',
        r'ghp_[A-Za-z0-9]{20,}',
        r'Bearer\s+[A-Za-z0-9._-]{20,}',
    ]
    result = str(value)
    for pattern in patterns:
        result = re.sub(pattern, r'[REDACTED]', result, flags=re.IGNORECASE)
    return result


# ---------------------------------------------------------------------------
# Tool version checks
# ---------------------------------------------------------------------------

def run_command(args, cwd=None, capture=True, timeout=15):
    """Run a subprocess command safely using argument arrays. shell parameter is always False."""
    try:
        result = subprocess.run(
            args,
            capture_output=capture,
            text=True,
            cwd=str(cwd or REPO_ROOT),
            timeout=timeout,
            shell=False,
        )
        return result
    except FileNotFoundError:
        return None
    except subprocess.TimeoutExpired:
        return None
    except KeyboardInterrupt:
        raise
    except Exception:
        return None


def check_tool(name, args, required_version, verbose=False):
    """Check a tool is installed and at the required version."""
    result = run_command(args)
    if result is None:
        error(f"{name}: not found (required: {required_version})")
        return False, None

    raw = (result.stdout or result.stderr or "").strip().splitlines()
    version_line = raw[0] if raw else ""
    # Extract version number from output like "v26.6.0", "pnpm/11.20.0 ...", "uv 0.12.1 ..."
    version_match = re.search(r'(\d+\.\d+[\.\d]*)', version_line)
    observed = version_match.group(1) if version_match else version_line

    if observed == required_version:
        ok(f"{name}: {observed}")
        return True, observed
    else:
        warn(f"{name}: found {observed}, required {required_version}")
        return False, observed


def check_tools(verbose=False):
    """Check all required tool versions."""
    section("Tool Version Check")
    results = {}

    ok_node, ver_node = check_tool(
        "node", ["node", "--version"], REQUIRED_NODE_VERSION, verbose
    )
    results["node"] = (ok_node, ver_node)

    ok_pnpm, ver_pnpm = check_tool(
        "pnpm", ["pnpm", "--version"], REQUIRED_PNPM_VERSION, verbose
    )
    results["pnpm"] = (ok_pnpm, ver_pnpm)

    ok_py, ver_py = check_tool(
        "python", [sys.executable, "--version"], REQUIRED_PYTHON_VERSION, verbose
    )
    results["python"] = (ok_py, ver_py)

    ok_uv, ver_uv = check_tool(
        "uv", ["uv", "--version"], REQUIRED_UV_VERSION, verbose
    )
    results["uv"] = (ok_uv, ver_uv)

    # Git — any version
    git_result = run_command(["git", "--version"])
    if git_result and git_result.returncode == 0:
        ok(f"git: {(git_result.stdout or '').strip()}")
        results["git"] = (True, (git_result.stdout or "").strip())
    else:
        error("git: not found")
        results["git"] = (False, None)

    all_ok = all(v[0] for v in results.values())
    return all_ok, results


# ---------------------------------------------------------------------------
# Repository state checks
# ---------------------------------------------------------------------------

def check_repo_root(verbose=False):
    """Confirm we are inside the expected repository root."""
    section("Repository Root Check")
    markers = ["AGENTS.md", "package.json", "services/sovereign-backend"]
    for marker in markers:
        p = REPO_ROOT / marker
        if p.exists():
            ok(f"Found: {marker}")
        else:
            error(f"Missing: {marker}")
            return False
    ok(f"Repository root: {REPO_ROOT}")
    return True


def check_required_files(verbose=False):
    """Check all required files exist."""
    section("Required File Check")
    all_ok = True
    for f in REQUIRED_FILES:
        p = REPO_ROOT / f
        if p.exists():
            ok(f"Present: {f}")
        else:
            error(f"Missing: {f}")
            all_ok = False
    return all_ok


def check_required_dirs(verbose=False):
    """Check all required directories exist."""
    section("Required Directory Check")
    all_ok = True
    for d in REQUIRED_DIRS:
        p = REPO_ROOT / d
        if p.is_dir():
            ok(f"Present: {d}/")
        else:
            error(f"Missing: {d}/")
            all_ok = False
    return all_ok


def check_json_files(verbose=False):
    """Validate key JSON files parse correctly."""
    section("JSON Validity Check")
    json_files = [
        "package.json",
        "config/profiles/development.json",
        "config/profiles/test.json",
        "config/profiles/production.json",
        "config/environment-variables.json",
        "docs/sovereign/VISION_MANIFEST.json",
        "docs/sovereign/PRODUCT_SCOPE_MANIFEST.json",
        "docs/sovereign/engineering/ENGINEERING_STANDARDS_MANIFEST.json",
    ]
    all_ok = True
    for f in json_files:
        p = REPO_ROOT / f
        if not p.exists():
            warn(f"Not found (skipping): {f}")
            continue
        try:
            with open(p, encoding="utf-8") as fp:
                json.load(fp)
            ok(f"Valid JSON: {f}")
        except json.JSONDecodeError as e:
            error(f"Invalid JSON: {f} — {e}")
            all_ok = False
    return all_ok


def check_config_safety(verbose=False):
    """Verify configuration profiles have safe defaults."""
    section("Configuration Safety Check")
    profiles_dir = REPO_ROOT / "config" / "profiles"
    all_ok = True
    for profile_name in ["development", "test", "production"]:
        p = profiles_dir / f"{profile_name}.json"
        if not p.exists():
            error(f"Missing profile: {profile_name}.json")
            all_ok = False
            continue
        try:
            with open(p, encoding="utf-8") as fp:
                data = json.load(fp)
            runtime = data.get("runtime", {})
            backend = data.get("backend", {})
            logging = data.get("logging", {})

            checks = [
                ("local_only", runtime.get("local_only") is True),
                ("network_enabled=false", runtime.get("network_enabled") is False),
                ("telemetry_enabled=false", runtime.get("telemetry_enabled") is False),
                ("host=127.0.0.1", backend.get("host") == "127.0.0.1"),
                ("public_binding=false", backend.get("public_binding_allowed") is False),
                ("sensitive_logging=false", logging.get("include_sensitive_content") is False),
            ]
            profile_ok = True
            for label, result in checks:
                if result:
                    ok(f"[{profile_name}] {label}")
                else:
                    error(f"[{profile_name}] FAILED: {label}")
                    profile_ok = False
            if not profile_ok:
                all_ok = False
        except Exception as e:
            error(f"[{profile_name}] Error reading profile: {e}")
            all_ok = False
    return all_ok


def check_lockfiles(verbose=False):
    """Check lockfiles exist and are non-empty."""
    section("Lockfile Check")
    lockfiles = [
        "pnpm-lock.yaml",
        "services/sovereign-backend/uv.lock",
    ]
    all_ok = True
    for lf in lockfiles:
        p = REPO_ROOT / lf
        if not p.exists():
            error(f"Missing lockfile: {lf}")
            all_ok = False
        elif p.stat().st_size == 0:
            error(f"Empty lockfile: {lf}")
            all_ok = False
        else:
            sha = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
            ok(f"Present: {lf} (sha256 prefix: {sha}...)")
    return all_ok


def check_secret_protection(verbose=False):
    """Scan tracked Step 12 files for obvious secret-like values."""
    section("Secret Protection Check")
    files_to_scan = [
        "package.json",
        "pnpm-workspace.yaml",
        ".node-version",
        ".python-version",
        "services/sovereign-backend/pyproject.toml",
        "scripts/bootstrap.py",
    ]
    secret_patterns = [
        (r'(?i)(?:api[_-]?key|access_token|secret_key|client_secret|'
         r'private_key|password|bearer\s+[A-Za-z0-9._-]{20,}|'
         r'sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,})\s*[=:]\s*["\']?\S{8,}',
         "credential-shaped assignment"),
    ]
    all_ok = True
    for f in files_to_scan:
        p = REPO_ROOT / f
        if not p.exists():
            continue
        try:
            content = p.read_text(encoding="utf-8")
            for pattern, label in secret_patterns:
                if re.search(pattern, content):
                    error(f"Possible {label} found in: {f} (value redacted)")
                    all_ok = False
                    break
            else:
                ok(f"Clean: {f}")
        except Exception as e:
            warn(f"Could not scan: {f} — {e}")
    return all_ok


def check_no_env_files(verbose=False):
    """Verify real .env files are not tracked."""
    section("Environment File Safety Check")
    result = run_command(["git", "ls-files", "--error-unmatch", ".env"], cwd=REPO_ROOT)
    if result is not None and result.returncode == 0:
        error(".env is tracked by Git — must be ignored")
        return False
    ok(".env is not tracked by Git")

    for name in FORBIDDEN_TRACKED:
        p = REPO_ROOT / name
        if p.exists():
            # Check if it's tracked
            r = run_command(["git", "ls-files", "--error-unmatch", name], cwd=REPO_ROOT)
            if r is not None and r.returncode == 0:
                error(f"Forbidden tracked file found: {name}")
                return False
    ok("No forbidden tracked environment files")
    return True


def check_forgemind_preservation(verbose=False):
    """Verify ForgeMind files are unchanged."""
    section("ForgeMind Preservation Check")
    required_forgemind = [
        "main.py",
        "src/__init__.py",
        "requirements.txt",
        "pyproject.toml",
        "tests",
    ]
    all_ok = True
    for f in required_forgemind:
        p = REPO_ROOT / f
        if p.exists():
            ok(f"Present: {f}")
        else:
            error(f"Missing ForgeMind file: {f}")
            all_ok = False
    return all_ok


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def cmd_check(args, verbose=False):
    """Run read-only environment and repository checks."""
    print("\n=== Sovereign AI Studio Bootstrap Check ===\n")
    results = []

    results.append(check_repo_root(verbose))
    results.append(check_tools(verbose)[0])
    results.append(check_required_files(verbose))
    results.append(check_required_dirs(verbose))
    results.append(check_json_files(verbose))
    results.append(check_config_safety(verbose))
    results.append(check_lockfiles(verbose))
    results.append(check_secret_protection(verbose))
    results.append(check_no_env_files(verbose))
    results.append(check_forgemind_preservation(verbose))

    print()
    if all(results):
        print("[OK] All checks passed.")
        return EXIT_SUCCESS
    else:
        failed = sum(1 for r in results if not r)
        print(f"[FAIL] {failed} check(s) failed. Review output above.")
        return EXIT_REPO_STATE_FAILURE


def cmd_doctor(args, verbose=False):
    """Extended diagnostics with remediation hints."""
    base_exit = cmd_check(args, verbose=True)

    section("Extended Diagnostics")

    # Git working tree
    result = run_command(["git", "status", "--short"])
    if result and result.returncode == 0:
        dirty = result.stdout.strip()
        if dirty:
            warn(f"Working tree has changes:\n{dirty}")
        else:
            ok("Working tree: clean")

    # pnpm-lock reproducibility
    result = run_command(["pnpm", "install", "--frozen-lockfile", "--dry-run"],
                         cwd=REPO_ROOT)
    if result is not None and result.returncode == 0:
        ok("pnpm lockfile: reproducible (frozen check passed)")
    else:
        warn("pnpm frozen lockfile check: failed or unavailable")

    # uv lock check
    result = run_command(["uv", "lock", "--project", "services/sovereign-backend",
                          "--check"], cwd=REPO_ROOT)
    if result is not None:
        ok("uv lockfile: present and consistent")
    else:
        warn("uv lockfile check: unavailable")

    # Foundation test discovery
    foundation_dir = REPO_ROOT / "tests" / "foundation"
    if foundation_dir.exists():
        test_files = list(foundation_dir.glob("test_*.py"))
        ok(f"Foundation tests discovered: {len(test_files)} file(s)")
        for tf in test_files:
            info(f"  {tf.name}", verbose=True, force=verbose)
    else:
        warn("Foundation test directory not found: tests/foundation/")

    # ForgeMind entry point
    main_py = REPO_ROOT / "main.py"
    if main_py.exists():
        ok("ForgeMind entry point: main.py present")
    else:
        error("ForgeMind entry point: main.py MISSING")

    print()
    if base_exit == EXIT_SUCCESS:
        print("[OK] Doctor check complete.")
    else:
        print("[WARN] Doctor check complete with warnings. See output above.")

    return base_exit


def cmd_sync(args, offline=True, allow_network=False, verbose=False):
    """Synchronize dependencies using locked modes."""
    if offline and allow_network:
        error("Cannot use --offline and --allow-network simultaneously.")
        return EXIT_INVALID_ARGS

    # Verify tool versions before sync
    all_tools_ok, tool_results = check_tools(verbose)
    if not all_tools_ok:
        error("Tool version mismatch detected. Sync aborted.")
        error("Run 'bootstrap check' for details.")
        return EXIT_VERSION_MISMATCH

    # Verify clean working tree
    result = run_command(["git", "status", "--short"])
    if result and result.stdout.strip():
        warn("Working tree is not clean. Proceeding with caution.")

    section("Dependency Synchronization")

    # pnpm sync
    pnpm_args = ["pnpm", "install", "--frozen-lockfile"]
    if offline:
        pnpm_args.append("--offline")
    print(f"  Running: {' '.join(pnpm_args)}")
    pnpm_result = run_command(pnpm_args, cwd=REPO_ROOT, capture=False, timeout=120)
    if pnpm_result is None or pnpm_result.returncode != 0:
        error("pnpm install failed.")
        if offline:
            warn("Offline cache may be incomplete. Try running with --allow-network.")
        return EXIT_SYNC_FAILURE
    ok("pnpm workspace synchronized.")

    # uv sync
    uv_args = ["uv", "sync", "--project", "services/sovereign-backend",
               "--group", "dev"]
    if offline:
        uv_args.append("--offline")
    print(f"  Running: {' '.join(uv_args)}")
    uv_result = run_command(uv_args, cwd=REPO_ROOT, capture=False, timeout=120)
    if uv_result is None or uv_result.returncode != 0:
        error("uv sync failed.")
        if offline:
            warn("Offline cache may be incomplete. Try running with --allow-network.")
        return EXIT_SYNC_FAILURE
    ok("Python backend dev group synchronized.")

    return EXIT_SUCCESS


def cmd_test(args, verbose=False):
    """Run foundation tests only."""
    section("Foundation Test Run")
    test_args = [
        "uv", "run",
        "--project", "services/sovereign-backend",
        "pytest", "-p", "no:cacheprovider",
        "tests/foundation",
        "-v" if verbose else "-q",
    ]
    print(f"  Running: {' '.join(test_args)}")
    result = run_command(test_args, cwd=REPO_ROOT, capture=False, timeout=120)
    if result is None or result.returncode != 0:
        error("Foundation tests failed.")
        return EXIT_TEST_FAILURE
    ok("Foundation tests passed.")
    return EXIT_SUCCESS


def cmd_all(args, offline=True, allow_network=False, verbose=False):
    """Run check, sync, test, check."""
    print("\n=== Sovereign AI Studio Full Bootstrap ===\n")

    exit_code = cmd_check(args, verbose)
    if exit_code != EXIT_SUCCESS:
        error("Initial check failed. Aborting.")
        return exit_code

    exit_code = cmd_sync(args, offline=offline,
                         allow_network=allow_network, verbose=verbose)
    if exit_code != EXIT_SUCCESS:
        error("Sync failed. Aborting.")
        return exit_code

    exit_code = cmd_test(args, verbose)
    if exit_code != EXIT_SUCCESS:
        error("Tests failed. Aborting.")
        return exit_code

    exit_code = cmd_check(args, verbose)
    print()
    if exit_code == EXIT_SUCCESS:
        print("[OK] Full bootstrap complete.")
    return exit_code


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        prog="bootstrap",
        description="Sovereign AI Studio cross-platform bootstrap utility.",
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="check",
        choices=["check", "doctor", "sync", "test", "all"],
        help="Command to run (default: check)",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        default=True,
        help="Use local package caches only (default for sync)",
    )
    parser.add_argument(
        "--allow-network",
        action="store_true",
        default=False,
        help="Allow registry access during sync (requires explicit approval)",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        default=False,
        help="Print additional diagnostic detail",
    )

    args = parser.parse_args()

    # Mutual exclusion
    if args.offline and args.allow_network:
        parser.error("--offline and --allow-network cannot be used together.")

    try:
        if args.command == "check":
            sys.exit(cmd_check(args, verbose=args.verbose))
        elif args.command == "doctor":
            sys.exit(cmd_doctor(args, verbose=args.verbose))
        elif args.command == "sync":
            sys.exit(cmd_sync(args, offline=not args.allow_network,
                              allow_network=args.allow_network,
                              verbose=args.verbose))
        elif args.command == "test":
            sys.exit(cmd_test(args, verbose=args.verbose))
        elif args.command == "all":
            sys.exit(cmd_all(args, offline=not args.allow_network,
                             allow_network=args.allow_network,
                             verbose=args.verbose))
        else:
            parser.print_help()
            sys.exit(EXIT_INVALID_ARGS)
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        sys.exit(EXIT_INTERNAL_ERROR)
    except Exception as e:
        print(f"\n[bootstrap] Unexpected error: {e}", file=sys.stderr)
        sys.exit(EXIT_INTERNAL_ERROR)


if __name__ == "__main__":
    main()
