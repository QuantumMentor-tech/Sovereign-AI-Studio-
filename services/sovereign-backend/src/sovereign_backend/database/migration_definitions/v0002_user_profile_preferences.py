"""
Migration v0002: user-profile-and-preferences — Step 26.
Creates sovereign_user_profile and sovereign_user_preferences tables.
No domain tables beyond these two are created in Step 26.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0002"]

VERSION = 2
NAME = "user-profile-and-preferences"

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_user_profile (
    profile_id   TEXT PRIMARY KEY,
    display_name TEXT,
    preferred_name TEXT,
    locale       TEXT NOT NULL DEFAULT 'en',
    time_zone    TEXT NOT NULL DEFAULT 'UTC',
    revision     INTEGER NOT NULL DEFAULT 1,
    created_at   TEXT NOT NULL,
    updated_at   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_user_preferences (
    preferences_id      TEXT PRIMARY KEY,
    onboarding_completed INTEGER NOT NULL DEFAULT 0,
    sidebar_collapsed    INTEGER NOT NULL DEFAULT 0,
    restore_last_route   INTEGER NOT NULL DEFAULT 1,
    last_route_id        TEXT DEFAULT 'home',
    motion_preference    TEXT NOT NULL DEFAULT 'system',
    revision             INTEGER NOT NULL DEFAULT 1,
    created_at           TEXT NOT NULL,
    updated_at           TEXT NOT NULL
);
"""


def _checksum(sql: str) -> str:
    return hashlib.sha256(sql.strip().encode("utf-8")).hexdigest()


CHECKSUM: str = _checksum(_SQL)


def apply(conn: sqlite3.Connection) -> None:
    """Apply migration. Called within an open transaction."""
    conn.executescript(_SQL)


class _MigrationDefinition:
    version: int = VERSION
    name: str = NAME
    checksum: str = CHECKSUM
    apply = staticmethod(apply)  # type: ignore[assignment]

    def __repr__(self) -> str:
        return f"<Migration v{self.version}: {self.name}>"


MIGRATION_V0002 = _MigrationDefinition()
