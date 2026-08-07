"""Database concurrency tests — Step 25."""
import asyncio
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.pragmas import apply_wal_mode


@pytest.fixture
async def db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_concurrent_reads_succeed(db):
    """Multiple concurrent reads from the same WAL database succeed."""
    path = db._config.db_path

    async def read() -> int:
        def _read():
            with open_connection(path) as conn:
                return conn.execute("SELECT 1").fetchone()[0]
        return await asyncio.to_thread(_read)

    results = await asyncio.gather(*[read() for _ in range(5)])
    assert all(r == 1 for r in results)


@pytest.mark.asyncio
async def test_write_lock_serializes_writes(db):
    """Concurrent write operations via execute_write are serialized."""
    path = db._config.db_path
    # Set up a table
    def setup():
        with open_connection(path) as conn:
            conn.execute("BEGIN")
            conn.execute("CREATE TABLE IF NOT EXISTS ctr (id INTEGER PRIMARY KEY, val INTEGER)")
            conn.execute("INSERT OR IGNORE INTO ctr VALUES (1, 0)")
            conn.execute("COMMIT")
    await asyncio.to_thread(setup)

    def increment():
        with open_connection(path) as conn:
            conn.execute("BEGIN")
            row = conn.execute("SELECT val FROM ctr WHERE id=1").fetchone()
            new_val = row[0] + 1
            conn.execute("UPDATE ctr SET val=? WHERE id=1", (new_val,))
            conn.execute("COMMIT")

    # Run 5 concurrent increments through the write lock
    await asyncio.gather(*[db.execute_write(increment) for _ in range(5)])

    def read_val():
        with open_connection(path) as conn:
            return conn.execute("SELECT val FROM ctr WHERE id=1").fetchone()[0]

    final_val = await asyncio.to_thread(read_val)
    assert final_val == 5


@pytest.mark.asyncio
async def test_failed_write_does_not_corrupt_db(db):
    """A failed write transaction rolls back and leaves DB intact."""
    path = db._config.db_path

    def setup():
        with open_connection(path) as conn:
            conn.execute("BEGIN")
            conn.execute("CREATE TABLE IF NOT EXISTS stable (id INTEGER PRIMARY KEY, val TEXT)")
            conn.execute("INSERT OR IGNORE INTO stable VALUES (1, 'original')")
            conn.execute("COMMIT")
    await asyncio.to_thread(setup)

    def bad_write():
        with open_connection(path) as conn:
            conn.execute("BEGIN")
            conn.execute("UPDATE stable SET val='modified' WHERE id=1")
            raise ValueError("forced failure")

    try:
        await db.execute_write(bad_write)
    except ValueError:
        pass

    def check_val():
        with open_connection(path) as conn:
            return conn.execute("SELECT val FROM stable WHERE id=1").fetchone()[0]

    val = await asyncio.to_thread(check_val)
    assert val == "original"
