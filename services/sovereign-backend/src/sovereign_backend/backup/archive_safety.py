"""
Archive safety validation — Step 30.
Prevents path traversal, symlinks, excessive size, and malformed entries.
"""
from __future__ import annotations
import zipfile
from pathlib import Path, PurePosixPath
from typing import Sequence

__all__ = [
    "ArchiveSafetyError", "validate_backup_archive", "validate_export_archive",
    "safe_read_entry", "BACKUP_REQUIRED_ENTRIES", "EXPORT_REQUIRED_ENTRIES",
]

# Entry limits
_MAX_ENTRIES = 100
_MAX_MANIFEST_BYTES = 1 * 1024 * 1024          # 1 MiB
_MAX_EXPORT_UNCOMPRESSED = 100 * 1024 * 1024   # 100 MiB
_MAX_BACKUP_UNCOMPRESSED = 10 * 1024 * 1024 * 1024  # 10 GiB
_MAX_COMPRESSION_RATIO = 100
_MAX_SINGLE_ENTRY_READ = 512 * 1024 * 1024     # 512 MiB safe read limit

BACKUP_REQUIRED_ENTRIES = frozenset({"manifest.json", "database/sovereign.sqlite3", "checksums.json"})
EXPORT_REQUIRED_ENTRIES = frozenset({
    "manifest.json", "checksums.json",
    "data/profile.json", "data/preferences.json",
    "data/projects.json", "data/workspaces.json",
    "data/selection.json", "data/models.json",
    "data/datasets.json", "data/artifacts.json",
})


class ArchiveSafetyError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


def _check_entry_path(name: str) -> None:
    """Reject dangerous archive entry names."""
    # Absolute paths
    if name.startswith("/") or name.startswith("\\"):
        raise ArchiveSafetyError("archive_path_absolute", f"Absolute path in archive: blocked.")
    # Drive letter (Windows)
    if len(name) >= 2 and name[1] == ":":
        raise ArchiveSafetyError("archive_path_drive", "Drive-letter path in archive: blocked.")
    # UNC path
    if name.startswith("//") or name.startswith("\\\\"):
        raise ArchiveSafetyError("archive_path_unc", "UNC path in archive: blocked.")
    # Path traversal
    parts = PurePosixPath(name).parts
    if ".." in parts:
        raise ArchiveSafetyError("archive_path_traversal", "Path traversal (..) in archive: blocked.")
    # Null bytes
    if "\x00" in name:
        raise ArchiveSafetyError("archive_path_null", "Null byte in archive entry name: blocked.")


def _check_entry_compression(info: zipfile.ZipInfo, max_uncompressed: int) -> None:
    uncomp = info.file_size
    comp = info.compress_size
    if uncomp > max_uncompressed:
        raise ArchiveSafetyError(
            "archive_entry_too_large",
            f"Archive entry exceeds size limit.",
        )
    if comp > 0 and uncomp > 0:
        ratio = uncomp / comp
        if ratio > _MAX_COMPRESSION_RATIO:
            raise ArchiveSafetyError(
                "archive_compression_ratio",
                "Archive entry has excessive compression ratio — possible zip bomb.",
            )


def validate_backup_archive(path: Path) -> list[zipfile.ZipInfo]:
    """Validate a .sovbackup archive. Returns list of ZipInfo on success."""
    if not path.exists():
        raise ArchiveSafetyError("archive_not_found", "Archive file not found.")
    try:
        with zipfile.ZipFile(path, "r") as zf:
            infos = zf.infolist()
    except zipfile.BadZipFile:
        raise ArchiveSafetyError("archive_corrupt", "Archive is not a valid ZIP file.")
    except Exception:
        raise ArchiveSafetyError("archive_read_error", "Could not read archive.")

    if len(infos) > _MAX_ENTRIES:
        raise ArchiveSafetyError("archive_too_many_entries",
                                 f"Archive has too many entries (max {_MAX_ENTRIES}).")

    entry_names = set()
    critical_dupes = {"manifest.json", "checksums.json", "database/sovereign.sqlite3"}
    seen_critical: set[str] = set()

    for info in infos:
        name = info.filename
        _check_entry_path(name)
        # Symlink check (external attr on Unix)
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            raise ArchiveSafetyError("archive_symlink", "Symlink entry in archive: blocked.")
        _check_entry_compression(info, _MAX_BACKUP_UNCOMPRESSED)
        if name in entry_names:
            raise ArchiveSafetyError("archive_duplicate_entry", f"Duplicate entry in archive.")
        entry_names.add(name)
        if name in critical_dupes:
            if name in seen_critical:
                raise ArchiveSafetyError("archive_duplicate_critical",
                                         f"Duplicate critical entry: {name}")
            seen_critical.add(name)

    # Required entries must be present
    missing = BACKUP_REQUIRED_ENTRIES - entry_names
    if missing:
        raise ArchiveSafetyError("archive_missing_entries",
                                 f"Required entries missing from backup.")
    return infos


def validate_export_archive(path: Path) -> list[zipfile.ZipInfo]:
    """Validate a .sovexport archive. Returns list of ZipInfo on success."""
    if not path.exists():
        raise ArchiveSafetyError("archive_not_found", "Archive file not found.")
    try:
        with zipfile.ZipFile(path, "r") as zf:
            infos = zf.infolist()
    except zipfile.BadZipFile:
        raise ArchiveSafetyError("archive_corrupt", "Archive is not a valid ZIP file.")
    except Exception:
        raise ArchiveSafetyError("archive_read_error", "Could not read archive.")

    if len(infos) > _MAX_ENTRIES:
        raise ArchiveSafetyError("archive_too_many_entries",
                                 f"Archive has too many entries (max {_MAX_ENTRIES}).")

    total_uncompressed = 0
    entry_names = set()
    for info in infos:
        name = info.filename
        _check_entry_path(name)
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            raise ArchiveSafetyError("archive_symlink", "Symlink entry in archive: blocked.")
        _check_entry_compression(info, _MAX_EXPORT_UNCOMPRESSED)
        total_uncompressed += info.file_size
        if total_uncompressed > _MAX_EXPORT_UNCOMPRESSED:
            raise ArchiveSafetyError("archive_total_size",
                                     "Archive total uncompressed size exceeds limit.")
        if name in entry_names:
            raise ArchiveSafetyError("archive_duplicate_entry", "Duplicate entry in archive.")
        entry_names.add(name)

    missing = EXPORT_REQUIRED_ENTRIES - entry_names
    if missing:
        raise ArchiveSafetyError("archive_missing_entries",
                                 "Required entries missing from export.")
    return infos


def safe_read_entry(zf: zipfile.ZipFile, name: str, max_bytes: int = _MAX_MANIFEST_BYTES) -> bytes:
    """Read a bounded archive entry. Raises ArchiveSafetyError if too large."""
    try:
        info = zf.getinfo(name)
    except KeyError:
        raise ArchiveSafetyError("archive_entry_missing", f"Entry not found in archive.")
    if info.file_size > max_bytes:
        raise ArchiveSafetyError("archive_entry_too_large",
                                 f"Archive entry exceeds maximum read size.")
    with zf.open(name) as f:
        data = f.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ArchiveSafetyError("archive_entry_too_large",
                                 "Archive entry exceeds maximum read size.")
    return data
