"""
Step 53: Sandboxed Terminal Execution package.
"""
from sovereign_backend.terminal_tools.ansi_sanitizer import sanitize_terminal_text
from sovereign_backend.terminal_tools.argument_validation import (
    ArgumentValidationError,
    assert_no_shell_metacharacters,
    validate_and_build_argv,
)
from sovereign_backend.terminal_tools.command_profiles import BUILTIN_COMMAND_PROFILES, CommandProfile
from sovereign_backend.terminal_tools.environment_policy import build_sanitized_environment
from sovereign_backend.terminal_tools.executable_discovery import (
    ExecutableDiscoveryError,
    resolve_approved_executable,
)
from sovereign_backend.terminal_tools.models import (
    CommandProposalRecord,
    SandboxBackendRecord,
    SandboxChangeSetRecord,
    SandboxCleanupRecord,
    TerminalExecutionRecord,
)
from sovereign_backend.terminal_tools.output_streaming import normalize_and_bound_output
from sovereign_backend.terminal_tools.repository import TerminalToolsRepository
from sovereign_backend.terminal_tools.resource_limits import ResourceLimits
from sovereign_backend.terminal_tools.sandbox_capabilities import (
    SandboxUnavailableError,
    select_sandbox_backend,
)
from sovereign_backend.terminal_tools.sandbox_registry import SandboxBackendRegistry
from sovereign_backend.terminal_tools.service import TerminalToolsService
from sovereign_backend.terminal_tools.workspace_snapshot import (
    SnapshotCreationError,
    create_ephemeral_workspace_snapshot,
)

__all__ = [
    "ArgumentValidationError",
    "BUILTIN_COMMAND_PROFILES",
    "CommandProfile",
    "CommandProposalRecord",
    "ExecutableDiscoveryError",
    "ResourceLimits",
    "SandboxBackendRecord",
    "SandboxBackendRegistry",
    "SandboxChangeSetRecord",
    "SandboxCleanupRecord",
    "SandboxUnavailableError",
    "SnapshotCreationError",
    "TerminalExecutionRecord",
    "TerminalToolsRepository",
    "TerminalToolsService",
    "assert_no_shell_metacharacters",
    "build_sanitized_environment",
    "create_ephemeral_workspace_snapshot",
    "normalize_and_bound_output",
    "resolve_approved_executable",
    "sanitize_terminal_text",
    "select_sandbox_backend",
    "validate_and_build_argv",
]
