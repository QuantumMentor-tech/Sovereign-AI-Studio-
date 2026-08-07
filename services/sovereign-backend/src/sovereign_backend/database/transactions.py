"""
Transaction helpers — Step 25.
Explicit begin/commit/rollback. Safe error mapping. Always close connection.
"""
from __future__ import annotations
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from sovereign_backend.database.connection import open_connection

__all__ = ["read_transaction", "write_transaction", "migration_transaction"]


@contextmanager
def read_transaction(
    db_path: Path,
    busy_timeout_ms: int = 5000,
) -> Generator[sqlite3.Connection, None, None]:
    """Short-lived read connection. No explicit transaction — SQLite defaults to autocommit for reads."""
    with open_connection(db_path, busy_timeout_ms=busy_timeout_ms) as conn:
        yield conn


@contextmanager
def write_transaction(
    db_path: Path,
    busy_timeout_ms: int = 5000,
) -> Generator[sqlite3.Connection, None, None]:
    """
    Explicit write transaction. Commits on success. Rolls back on any exception.
    Caller must hold the write serialization lock before entering.
    """
    with open_connection(db_path, busy_timeout_ms=busy_timeout_ms) as conn:
        conn.execute("BEGIN")
        try:
            yield conn
            conn.execute("COMMIT")
        except Exception:
            try:
                conn.execute("ROLLBACK")
            except Exception:
                pass
            raise


@contextmanager
def migration_transaction(
    db_path: Path,
    busy_timeout_ms: int = 5000,
) -> Generator[sqlite3.Connection, None, None]:
    """
    Migration transaction using BEGIN IMMEDIATE to prevent concurrent migrations.
    Commits on success. Rolls back on any exception.
    """
    with open_connection(db_path, busy_timeout_ms=busy_timeout_ms) as conn:
        conn.execute("BEGIN IMMEDIATE")
        try:
            yield conn
            conn.execute("COMMIT")
        except Exception:
            try:
                conn.execute("ROLLBACK")
            except Exception:
                pass
            raise
