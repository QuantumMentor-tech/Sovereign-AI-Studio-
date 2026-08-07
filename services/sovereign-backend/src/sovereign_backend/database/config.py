"""
Database configuration — Step 25.
Trusted data directory from environment. Fixed filename. No renderer input.
"""
from __future__ import annotations
import os
from pathlib import Path

__all__ = [
    "DATABASE_FILENAME",
    "DEFAULT_BUSY_TIMEOUT_MS",
    "get_database_config",
    "DatabaseConfig",
]

DATABASE_FILENAME: str = "sovereign.sqlite3"
DEFAULT_BUSY_TIMEOUT_MS: int = 5000
_DATA_DIR_ENV: str = "SOVEREIGN_BACKEND_DATA_DIR"
_AUTO_MIGRATE_ENV: str = "SOVEREIGN_BACKEND_AUTO_APPLY_MIGRATIONS"
_BUSY_TIMEOUT_ENV: str = "SOVEREIGN_BACKEND_SQLITE_BUSY_TIMEOUT_MS"


class DatabaseConfig:
    """Immutable resolved database configuration. No path exposed to renderer."""

    def __init__(
        self,
        data_dir: Path,
        auto_apply_migrations: bool = False,
        busy_timeout_ms: int = DEFAULT_BUSY_TIMEOUT_MS,
    ) -> None:
        if not isinstance(data_dir, Path):
            raise TypeError("data_dir must be a pathlib.Path")
        if not data_dir.is_absolute():
            raise ValueError("data_dir must be an absolute path")
        self._data_dir = data_dir
        self._auto_apply_migrations = auto_apply_migrations
        self._busy_timeout_ms = max(1000, int(busy_timeout_ms))

    @property
    def db_path(self) -> Path:
        """Absolute path to the database file. Never exposed to renderer."""
        return self._data_dir / DATABASE_FILENAME

    @property
    def data_dir(self) -> Path:
        return self._data_dir

    @property
    def auto_apply_migrations(self) -> bool:
        return self._auto_apply_migrations

    @property
    def busy_timeout_ms(self) -> int:
        return self._busy_timeout_ms


def get_database_config(environ: dict[str, str] | None = None) -> DatabaseConfig:
    """Load database configuration from the environment. Raises ValueError when data dir is absent."""
    env = environ if environ is not None else dict(os.environ)

    raw_dir = env.get(_DATA_DIR_ENV, "").strip()
    if not raw_dir:
        raise ValueError(
            f"{_DATA_DIR_ENV} is required but not set. "
            "Supply a trusted absolute path through the backend child environment."
        )

    data_dir = Path(raw_dir).resolve()
    if not data_dir.is_absolute():
        raise ValueError(f"{_DATA_DIR_ENV} must be an absolute path. Got: {raw_dir!r}")

    auto_migrate = env.get(_AUTO_MIGRATE_ENV, "false").lower() in ("1", "true", "yes")
    busy_ms = int(env.get(_BUSY_TIMEOUT_ENV, str(DEFAULT_BUSY_TIMEOUT_MS)))

    return DatabaseConfig(
        data_dir=data_dir,
        auto_apply_migrations=auto_migrate,
        busy_timeout_ms=busy_ms,
    )
