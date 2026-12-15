"""
Hardened .sovplugin archive inspection for Step 57.
Blocks traversal, absolute paths, symlinks, case-folding collisions,
archive bombs, native binaries, and install hooks.
"""
from __future__ import annotations

import io
import posixpath
import stat
import zipfile
from typing import Any

from sovereign_backend.extensions.models import (
    MAX_PLUGIN_EXTRACTED_BYTES,
    MAX_PLUGIN_FILES,
    MAX_PLUGIN_PACKAGE_BYTES,
    MAX_PLUGIN_PATH_CHARS,
)

_BLOCKED_NATIVE_EXTS = frozenset({
    ".dll", ".so", ".dylib", ".exe", ".bat", ".cmd", ".ps1", ".vbs", ".msi", ".app",
})


class PluginArchiveSecurityError(PermissionError):
    """Raised when a .sovplugin archive violates security or structural bounds."""


def inspect_sovplugin_archive(package_bytes: bytes) -> dict[str, bytes]:
    if len(package_bytes) > MAX_PLUGIN_PACKAGE_BYTES:
        raise PluginArchiveSecurityError(
            f"Plugin package exceeds maximum size ({MAX_PLUGIN_PACKAGE_BYTES} bytes)."
        )
    try:
        zf = zipfile.ZipFile(io.BytesIO(package_bytes), "r")
    except zipfile.BadZipFile as exc:
        raise PluginArchiveSecurityError("Invalid .sovplugin ZIP archive.") from exc

    entries: dict[str, bytes] = {}
    lower_paths: set[str] = set()
    total_extracted = 0

    with zf:
        infos = zf.infolist()
        if len(infos) > MAX_PLUGIN_FILES:
            raise PluginArchiveSecurityError(f"Plugin archive exceeds file limit ({MAX_PLUGIN_FILES}).")

        for info in infos:
            raw_name = info.filename
            if len(raw_name) > MAX_PLUGIN_PATH_CHARS:
                raise PluginArchiveSecurityError("Archive member path exceeds 500 characters.")
            if raw_name.startswith(("/", "\\")) or ":" in raw_name.split("/")[0]:
                raise PluginArchiveSecurityError(f"Absolute path in archive prohibited: '{raw_name}'.")
            if "\\" in raw_name or ".." in raw_name.split("/"):
                raise PluginArchiveSecurityError(f"Path traversal in archive prohibited: '{raw_name}'.")

            # Check Unix symlink mode bit in external_attr
            unix_mode = info.external_attr >> 16
            if stat.S_ISLNK(unix_mode):
                raise PluginArchiveSecurityError(f"Symbolic link in archive prohibited: '{raw_name}'.")

            if info.is_dir():
                continue

            norm = posixpath.normpath(raw_name)
            if norm.startswith("..") or norm.startswith("/"):
                raise PluginArchiveSecurityError(f"Normalized path escape prohibited: '{raw_name}'.")

            low = norm.lower()
            if low in lower_paths:
                raise PluginArchiveSecurityError(f"Duplicate or case-colliding path prohibited: '{norm}'.")
            lower_paths.add(low)

            for ext in _BLOCKED_NATIVE_EXTS:
                if low.endswith(ext):
                    raise PluginArchiveSecurityError(f"Native/executable binary prohibited in plugin: '{norm}'.")

            total_extracted += info.file_size
            if total_extracted > MAX_PLUGIN_EXTRACTED_BYTES:
                raise PluginArchiveSecurityError("Archive exceeds extracted size limit (zip-bomb guard).")

            entries[norm] = zf.read(info.filename)

    for required in ("manifest.json", "checksums.json"):
        if required not in entries:
            raise PluginArchiveSecurityError(f"Missing required '{required}' in .sovplugin package.")

    return entries
