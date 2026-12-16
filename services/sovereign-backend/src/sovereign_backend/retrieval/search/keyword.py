"""
Local SQLite FTS5 keyword search with lexical fallback for Step 62.
"""
from __future__ import annotations

import re
import sqlite3

_TOKEN_RE = re.compile(r"[A-Za-z0-9_]+")


def probe_fts5_available(conn: sqlite3.Connection) -> bool:
    try:
        conn.execute("SELECT name FROM sqlite_master WHERE name = 'sovereign_retrieval_chunks_fts'").fetchone()
        return True
    except sqlite3.Error:
        return False


def build_safe_fts_query(raw_query: str) -> str:
    terms = _TOKEN_RE.findall(raw_query or "")
    if not terms:
        return ""
    return " OR ".join(f'"{t}"' for t in terms[:20])
