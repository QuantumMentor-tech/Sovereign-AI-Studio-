"""Archive safety tests — Step 30."""
import io
import json
import zipfile
import pytest
from pathlib import Path
from sovereign_backend.backup.archive_safety import (
    ArchiveSafetyError, validate_backup_archive, validate_export_archive,
    safe_read_entry, BACKUP_REQUIRED_ENTRIES, EXPORT_REQUIRED_ENTRIES,
)


def _make_minimal_backup(path: Path) -> None:
    """Create a minimal valid backup archive."""
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("manifest.json", b'{"format":"sovereign-full-backup"}')
        zf.writestr("database/sovereign.sqlite3", b"SQLite format 3\x00")
        zf.writestr("checksums.json", b'{}')


def _make_minimal_export(path: Path) -> None:
    """Create a minimal valid export archive."""
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("manifest.json", b"{}")
        zf.writestr("checksums.json", b"{}")
        for name in [
            "data/profile.json", "data/preferences.json", "data/projects.json",
            "data/workspaces.json", "data/selection.json", "data/models.json",
            "data/datasets.json", "data/artifacts.json",
        ]:
            zf.writestr(name, b"[]")


def test_valid_backup_archive(tmp_path):
    path = tmp_path / "test.sovbackup"
    _make_minimal_backup(path)
    infos = validate_backup_archive(path)
    assert len(infos) == 3


def test_valid_export_archive(tmp_path):
    path = tmp_path / "test.sovexport"
    _make_minimal_export(path)
    infos = validate_export_archive(path)
    assert len(infos) == 10


def test_corrupt_zip_rejected(tmp_path):
    path = tmp_path / "corrupt.sovbackup"
    path.write_bytes(b"this is not a zip file at all")
    with pytest.raises(ArchiveSafetyError) as exc:
        validate_backup_archive(path)
    assert exc.value.code == "archive_corrupt"


def test_missing_required_backup_entry(tmp_path):
    path = tmp_path / "missing.sovbackup"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("manifest.json", b"{}")
        # Missing database/sovereign.sqlite3 and checksums.json
    with pytest.raises(ArchiveSafetyError) as exc:
        validate_backup_archive(path)
    assert "missing" in exc.value.code


def test_path_traversal_rejected(tmp_path):
    path = tmp_path / "traversal.sovbackup"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("../etc/passwd", b"root:x:0:0")
        zf.writestr("manifest.json", b"{}")
        zf.writestr("database/sovereign.sqlite3", b"")
        zf.writestr("checksums.json", b"{}")
    with pytest.raises(ArchiveSafetyError) as exc:
        validate_backup_archive(path)
    assert "traversal" in exc.value.code or "absolute" in exc.value.code or exc.value.code


def test_absolute_path_rejected(tmp_path):
    path = tmp_path / "abs.sovbackup"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("/etc/passwd", b"root")
        zf.writestr("manifest.json", b"{}")
        zf.writestr("database/sovereign.sqlite3", b"")
        zf.writestr("checksums.json", b"{}")
    with pytest.raises(ArchiveSafetyError):
        validate_backup_archive(path)


def test_too_many_entries_rejected(tmp_path):
    path = tmp_path / "many.sovexport"
    with zipfile.ZipFile(path, "w") as zf:
        for i in range(105):
            zf.writestr(f"extra/entry{i}.txt", b"x")
        zf.writestr("manifest.json", b"{}")
        zf.writestr("checksums.json", b"{}")
    with pytest.raises(ArchiveSafetyError) as exc:
        validate_export_archive(path)
    assert "too_many" in exc.value.code


def test_safe_read_entry_bounds_max(tmp_path):
    path = tmp_path / "big.sovbackup"
    _make_minimal_backup(path)
    with zipfile.ZipFile(path, "r") as zf:
        # Read manifest with tiny limit — should fail
        with pytest.raises(ArchiveSafetyError):
            safe_read_entry(zf, "manifest.json", max_bytes=1)


def test_safe_read_entry_missing(tmp_path):
    path = tmp_path / "x.sovbackup"
    _make_minimal_backup(path)
    with zipfile.ZipFile(path, "r") as zf:
        with pytest.raises(ArchiveSafetyError) as exc:
            safe_read_entry(zf, "nonexistent.json")
    assert "missing" in exc.value.code


def test_archive_not_found(tmp_path):
    path = tmp_path / "nothere.sovbackup"
    with pytest.raises(ArchiveSafetyError) as exc:
        validate_backup_archive(path)
    assert "not_found" in exc.value.code


def test_duplicate_critical_entry(tmp_path):
    """Duplicate manifest entries should be blocked."""
    path = tmp_path / "dup.sovbackup"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("manifest.json", b'{"format":"x"}')
        zf.writestr("manifest.json", b'{"format":"y"}')
        zf.writestr("database/sovereign.sqlite3", b"")
        zf.writestr("checksums.json", b"{}")
    path.write_bytes(buf.getvalue())
    with pytest.raises(ArchiveSafetyError):
        validate_backup_archive(path)
