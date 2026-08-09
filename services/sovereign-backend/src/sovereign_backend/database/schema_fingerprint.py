"""
Schema fingerprint — Step 29.
Deterministic SHA-256 of the applied migration set.
Does not include: database path, user data, file modification time, database ID.
Stable for same applied migration set. Changes when set changes.
"""
from __future__ import annotations
import hashlib
import sqlite3
from pathlib import Path

from sovereign_backend.database.connection import open_connection

__all__ = ["compute_fingerprint", "FINGERPRINT_SHORT_LENGTH"]

FINGERPRINT_SHORT_LENGTH = 12


def compute_fingerprint(
    applied_versions: list[int],
    applied_names: list[str],
    applied_checksums: list[str],
    current_schema_version: int,
) -> str:
    """
    Compute a deterministic SHA-256 fingerprint of the applied migration set.
    Inputs must be ordered by ascending migration version.
    """
    h = hashlib.sha256()
    h.update(f"schema_version:{current_schema_version}".encode("utf-8"))
    for version, name, checksum in zip(
        sorted(applied_versions),
        [n for _, n in sorted(zip(applied_versions, applied_names))],
        [c for _, c in sorted(zip(applied_versions, applied_checksums))],
    ):
        h.update(f"|v{version}:{name}:{checksum}".encode("utf-8"))
    return h.hexdigest()


def compute_fingerprint_from_db(db_path: Path, busy_timeout_ms: int = 5000) -> str | None:
    """Compute fingerprint by reading migration records from the database."""
    try:
        with open_connection(db_path, busy_timeout_ms=busy_timeout_ms) as conn:
            rows = conn.execute(
                "SELECT version, name, checksum FROM sovereign_schema_migrations ORDER BY version ASC"
            ).fetchall()
        if not rows:
            return compute_fingerprint([], [], [], 0)
        versions = [r[0] for r in rows]
        names = [r[1] for r in rows]
        checksums = [r[2] for r in rows]
        current_version = max(versions)
        return compute_fingerprint(versions, names, checksums, current_version)
    except Exception:
        return None


def short_fingerprint(fingerprint: str) -> str:
    return fingerprint[:FINGERPRINT_SHORT_LENGTH]
