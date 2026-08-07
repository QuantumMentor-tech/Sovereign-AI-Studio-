"""
SQLite pragma enforcement — Step 25.
Every connection must have these pragmas applied immediately after opening.
"""
from __future__ import annotations
import sqlite3

__all__ = ["apply_connection_pragmas", "apply_wal_mode", "verify_pragmas"]

# Required per-connection pragmas
_CONNECTION_PRAGMAS = [
    "PRAGMA foreign_keys = ON",
    "PRAGMA busy_timeout = {busy_timeout_ms}",
    "PRAGMA synchronous = NORMAL",
]

# Database-level initialization pragma (WAL persists across connections)
_WAL_PRAGMA = "PRAGMA journal_mode = WAL"


def apply_connection_pragmas(conn: sqlite3.Connection, busy_timeout_ms: int = 5000) -> None:
    """Apply required pragmas to every newly opened connection."""
    conn.execute(f"PRAGMA foreign_keys = ON")
    conn.execute(f"PRAGMA busy_timeout = {int(busy_timeout_ms)}")
    conn.execute(f"PRAGMA synchronous = NORMAL")


def apply_wal_mode(conn: sqlite3.Connection) -> str:
    """Set WAL journal mode. Returns the resulting mode string."""
    row = conn.execute(_WAL_PRAGMA).fetchone()
    return row[0] if row else "unknown"


def verify_pragmas(conn: sqlite3.Connection) -> dict[str, object]:
    """Return a dict of current pragma values for verification."""
    return {
        "foreign_keys": conn.execute("PRAGMA foreign_keys").fetchone()[0],
        "journal_mode": conn.execute("PRAGMA journal_mode").fetchone()[0],
        "synchronous": conn.execute("PRAGMA synchronous").fetchone()[0],
        "busy_timeout": conn.execute("PRAGMA busy_timeout").fetchone()[0],
    }
