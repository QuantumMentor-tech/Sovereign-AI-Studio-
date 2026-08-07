"""
Migration v0001: initial-system-schema — Step 25.
Creates only system-level tables. No domain tables.
No job tables. No user tables. No profile tables.
"""
from __future__ import annotations
import hashlib
import sqlite3
from typing import Callable

__all__ = ["MIGRATION_V0001"]

VERSION = 1
NAME = "initial-system-schema"

# Canonical SQL — must NEVER be edited after release.
# Add a new migration for any future schema changes.
_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_schema_migrations (
    version            INTEGER PRIMARY KEY,
    name               TEXT    NOT NULL,
    checksum           TEXT    NOT NULL,
    applied_at         TEXT    NOT NULL,
    application_version TEXT   NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_database_metadata (
    key        TEXT PRIMARY KEY,
    value      TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def _checksum(sql: str) -> str:
    """SHA-256 of the canonical SQL, stripped of leading/trailing whitespace."""
    return hashlib.sha256(sql.strip().encode("utf-8")).hexdigest()


CHECKSUM: str = _checksum(_SQL)


def apply(conn: sqlite3.Connection) -> None:
    """Apply this migration. Called within an open transaction."""
    conn.executescript(_SQL)


class _MigrationDefinition:
    version: int = VERSION
    name: str = NAME
    checksum: str = CHECKSUM
    apply: Callable[[sqlite3.Connection], None] = staticmethod(apply)  # type: ignore[assignment]

    def __repr__(self) -> str:
        return f"<Migration v{self.version}: {self.name}>"


MIGRATION_V0001 = _MigrationDefinition()
