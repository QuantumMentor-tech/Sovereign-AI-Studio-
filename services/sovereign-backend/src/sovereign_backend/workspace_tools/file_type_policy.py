"""
Special-file and regular-file type validation for Step 52.
Rejects device files, named pipes, sockets, block/char devices.
"""
from __future__ import annotations

import os
import stat
from pathlib import Path


class SpecialFileError(ValueError):
    """Raised when a target is a special file (pipe, socket, device, etc.)."""


def assert_regular_file_or_dir(path: Path) -> str:
    st = os.lstat(path)
    mode = st.st_mode
    if stat.S_ISFIFO(mode) or stat.S_ISSOCK(mode) or stat.S_ISBLK(mode) or stat.S_ISCHR(mode):
        raise SpecialFileError("Special files (pipes, sockets, devices) are prohibited.")
    if stat.S_ISLNK(mode):
        raise SpecialFileError("Symbolic links are prohibited.")
    if stat.S_ISREG(mode):
        return "file"
    if stat.S_ISDIR(mode):
        return "directory"
    raise SpecialFileError("Unsupported filesystem entry type.")
