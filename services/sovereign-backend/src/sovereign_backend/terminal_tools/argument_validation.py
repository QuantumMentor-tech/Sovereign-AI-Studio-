"""
Strict argument grammar and shell-metacharacter rejection for Step 53.
"""
from __future__ import annotations

import re

_SHELL_META_RE = re.compile(r"(&&|\|\||[;|><`]|\$\(|%[A-Za-z0-9_]+%|\$\{[^}]+\})")
_BLOCKED_PM_SUBCOMMANDS: frozenset[str] = frozenset({
    "install",
    "i",
    "add",
    "remove",
    "rm",
    "publish",
    "link",
    "global",
    "exec",
    "dlx",
})


class ArgumentValidationError(ValueError):
    """Raised when command arguments violate profile grammar or contain shell metacharacters."""


def assert_no_shell_metacharacters(value: str) -> None:
    if "\x00" in value or "\n" in value or "\r" in value:
        raise ArgumentValidationError("Control characters and newlines are prohibited in arguments.")
    if _SHELL_META_RE.search(value):
        raise ArgumentValidationError(f"Shell metacharacters are prohibited in argument '{value}'.")


def validate_and_build_argv(
    profile_id: str,
    logical_args: dict[str, object],
    *,
    approved_scripts: set[str] | None = None,
) -> tuple[list[str], str]:
    """Convert validated logical inputs into (argv, safe_display_command)."""
    if profile_id == "terminal.python-version":
        argv = ["--version"]
        return argv, "python --version"

    if profile_id == "terminal.node-version":
        argv = ["--version"]
        return argv, "node --version"

    if profile_id == "terminal.package-manager-version":
        argv = ["--version"]
        return argv, "pnpm --version"

    if profile_id == "terminal.python-pytest":
        argv = ["-m", "pytest"]
        target = logical_args.get("test_target")
        if target is not None:
            if not isinstance(target, str) or not target.strip() or target.startswith("-"):
                raise ArgumentValidationError("Invalid test_target.")
            assert_no_shell_metacharacters(target)
            if ".." in target or target.startswith(("/", "\\")):
                raise ArgumentValidationError("test_target must be a safe relative path.")
            argv.append(target.strip())
        kw = logical_args.get("keyword_filter")
        if kw is not None:
            if not isinstance(kw, str) or len(kw) > 100:
                raise ArgumentValidationError("Invalid keyword_filter.")
            assert_no_shell_metacharacters(kw)
            argv.extend(["-k", kw])
        maxfail = logical_args.get("maximum_failures")
        if maxfail is not None:
            if not isinstance(maxfail, int) or maxfail < 1 or maxfail > 100:
                raise ArgumentValidationError("maximum_failures must be 1..100.")
            argv.extend(["--maxfail", str(maxfail)])
        if logical_args.get("quiet") is True:
            argv.append("-q")
        return argv, "python " + " ".join(argv)

    if profile_id == "terminal.package-script":
        script_name = logical_args.get("script_name")
        if not isinstance(script_name, str) or not script_name.strip():
            raise ArgumentValidationError("script_name is required.")
        s_clean = script_name.strip()
        assert_no_shell_metacharacters(s_clean)
        if s_clean.lower() in _BLOCKED_PM_SUBCOMMANDS:
            raise ArgumentValidationError(f"Package manager subcommand '{s_clean}' is blocked.")
        if not re.match(r"^[a-zA-Z0-9:_-]{1,64}$", s_clean):
            raise ArgumentValidationError("Invalid script_name format.")
        if approved_scripts is not None and s_clean not in approved_scripts:
            raise ArgumentValidationError(f"Script '{s_clean}' is not declared in approved package manifest.")
        argv = ["run", s_clean]
        return argv, f"pnpm run {s_clean}"

    raise ArgumentValidationError(f"Unsupported command_profile_id '{profile_id}'.")
