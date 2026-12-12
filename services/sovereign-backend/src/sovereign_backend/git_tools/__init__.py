"""
Step 54: Git and Repository Management Tools package.
"""
from sovereign_backend.git_tools.branches import BranchValidationError, validate_local_branch_name
from sovereign_backend.git_tools.filter_policy import CustomFilterBlockedError, assert_no_custom_filters
from sovereign_backend.git_tools.git_discovery import GitExecutableInfo, discover_trusted_git
from sovereign_backend.git_tools.git_invocation import (
    BLOCKED_GIT_SUBCOMMANDS,
    GitInvocationPolicyError,
    run_safe_git,
)
from sovereign_backend.git_tools.locking import RepositoryLockError, RepositoryLockManager
from sovereign_backend.git_tools.models import (
    GitOperationRecord,
    GitProposalRecord,
    GitRepositoryRecord,
)
from sovereign_backend.git_tools.repository import GitToolsRepository
from sovereign_backend.git_tools.repository_validation import (
    RepoValidationOutcome,
    validate_local_repository,
)
from sovereign_backend.git_tools.service import GitToolsService

__all__ = [
    "BLOCKED_GIT_SUBCOMMANDS",
    "BranchValidationError",
    "CustomFilterBlockedError",
    "GitExecutableInfo",
    "GitInvocationPolicyError",
    "GitOperationRecord",
    "GitProposalRecord",
    "GitRepositoryRecord",
    "GitToolsRepository",
    "GitToolsService",
    "RepoValidationOutcome",
    "RepositoryLockError",
    "RepositoryLockManager",
    "assert_no_custom_filters",
    "discover_trusted_git",
    "run_safe_git",
    "validate_local_branch_name",
    "validate_local_repository",
]
