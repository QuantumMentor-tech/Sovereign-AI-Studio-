"""
Symbolic link and Windows reparse-point rejection for Step 52.
Never follows symlinks or junctions.
"""
from __future__ import annotations

import os
import stat
from pathlib import Path

FILE_ATTRIBUTE_REPARSE_POINT = 0x0400


class SymlinkPolicyError(ValueError):
    """Raised when a symbolic link, junction, or unsafe reparse point is detected."""


def is_reparse_or_symlink(path: Path) -> bool:
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        return False
    except OSError:
        return True

    if stat.S_ISLNK(st.st_mode):
        return True
    file_attrs = getattr(st, "st_file_attributes", 0)
    if file_attrs & FILE_ATTRIBUTE_REPARSE_POINT:
        return True
    return False


def assert_not_symlink_or_reparse(path: Path) -> None:
    if is_reparse_or_symlink(path):
        raise SymlinkPolicyError("Symbolic links, junctions, and reparse points are blocked.")
