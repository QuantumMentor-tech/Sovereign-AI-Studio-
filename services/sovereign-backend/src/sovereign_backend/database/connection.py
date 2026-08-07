"""
SQLite connection factory — Step 25.
Short-lived connections. sqlite3.Row factory. Always closed.
No global connection. No connection exposed outside this package.
"""
from __future__ import annotations
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from sovereign_backend.database.pragmas import apply_connection_pragmas

__all__ = ["open_connection", "DatabaseConfig"]


@contextmanager
def open_connection(
    db_path: Path,
    busy_timeout_ms: int = 5000,
) -> Generator[sqlite3.Connection, None, None]:
    """
    Context manager for a short-lived SQLite connection.
    Applies required pragmas. Always closes. sqlite3.Row factory.
    """
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(str(db_path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        apply_connection_pragmas(conn, busy_timeout_ms=busy_timeout_ms)
        yield conn
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
