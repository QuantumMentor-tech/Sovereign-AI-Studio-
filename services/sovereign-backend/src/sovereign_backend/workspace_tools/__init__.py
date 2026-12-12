"""
Step 52: Safe File and Workspace Tools package.
"""
from sovereign_backend.workspace_tools.atomic_writes import AtomicWriteError, atomic_write_utf8
from sovereign_backend.workspace_tools.diffing import build_unified_diff
from sovereign_backend.workspace_tools.file_type_policy import SpecialFileError, assert_regular_file_or_dir
from sovereign_backend.workspace_tools.models import (
    ChangeOperationRecord,
    ChangeProposalRecord,
    ChangeSnapshotRecord,
    QuarantineItemRecord,
    RollbackOperationRecord,
    WorkspaceRootRecord,
)
from sovereign_backend.workspace_tools.patch_parser import PatchParseError, apply_parsed_hunks, parse_unified_patch
from sovereign_backend.workspace_tools.path_policy import (
    PathConfinementError,
    normalize_relative_path,
    resolve_confined_path,
)
from sovereign_backend.workspace_tools.protected_files import (
    contains_secret_signature,
    is_protected_relative_path,
)
from sovereign_backend.workspace_tools.quarantine import QuarantineError, move_to_quarantine, restore_from_quarantine
from sovereign_backend.workspace_tools.repository import WorkspaceToolsRepository
from sovereign_backend.workspace_tools.rollback import RollbackConflictError, rollback_change_operation
from sovereign_backend.workspace_tools.root_registry import WorkspaceRootRegistry
from sovereign_backend.workspace_tools.root_validation import (
    WorkspaceRootValidationError,
    validate_candidate_root_path,
)
from sovereign_backend.workspace_tools.service import WorkspaceToolsService
from sovereign_backend.workspace_tools.snapshots import SnapshotLimitError, create_bounded_snapshot
from sovereign_backend.workspace_tools.symlink_policy import SymlinkPolicyError, assert_not_symlink_or_reparse
from sovereign_backend.workspace_tools.text_detection import BinaryFileError, compute_bytes_digest, decode_utf8_text
from sovereign_backend.workspace_tools.unicode_policy import UnicodePathError, validate_segment_unicode

__all__ = [
    "AtomicWriteError",
    "BinaryFileError",
    "ChangeOperationRecord",
    "ChangeProposalRecord",
    "ChangeSnapshotRecord",
    "PatchParseError",
    "PathConfinementError",
    "QuarantineError",
    "QuarantineItemRecord",
    "RollbackConflictError",
    "RollbackOperationRecord",
    "SnapshotLimitError",
    "SpecialFileError",
    "SymlinkPolicyError",
    "UnicodePathError",
    "WorkspaceRootRecord",
    "WorkspaceRootRegistry",
    "WorkspaceRootValidationError",
    "WorkspaceToolsRepository",
    "WorkspaceToolsService",
    "apply_parsed_hunks",
    "assert_not_symlink_or_reparse",
    "assert_regular_file_or_dir",
    "atomic_write_utf8",
    "build_unified_diff",
    "compute_bytes_digest",
    "contains_secret_signature",
    "create_bounded_snapshot",
    "decode_utf8_text",
    "is_protected_relative_path",
    "move_to_quarantine",
    "normalize_relative_path",
    "parse_unified_patch",
    "resolve_confined_path",
    "restore_from_quarantine",
    "rollback_change_operation",
    "validate_candidate_root_path",
    "validate_segment_unicode",
]
