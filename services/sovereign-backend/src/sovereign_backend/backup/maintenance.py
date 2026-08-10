"""
Maintenance mode coordinator — Step 30.
Thread-safe flag that blocks writes and new jobs during backup/restore operations.
"""
from __future__ import annotations
import asyncio
import threading
import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

__all__ = ["MaintenanceMode", "MaintenanceError"]

logger = logging.getLogger(__name__)


class MaintenanceError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


class MaintenanceMode:
    """
    Process-level maintenance mode flag.
    One instance per process. Blocks write operations during backup/restore.
    """
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._active = False
        self._reason: str = ""

    @property
    def is_active(self) -> bool:
        return self._active

    @property
    def reason(self) -> str:
        return self._reason

    def enter(self, reason: str = "backup-restore") -> None:
        """Enter maintenance mode. Raises if already active."""
        with self._lock:
            if self._active:
                raise MaintenanceError(
                    "maintenance_mode_already_active",
                    "Another backup or restore operation is already in progress.",
                )
            self._active = True
            self._reason = reason
            logger.info('{"event": "maintenance_mode_entered", "reason": "%s"}', reason)

    def exit(self) -> None:
        """Exit maintenance mode."""
        with self._lock:
            self._active = False
            self._reason = ""
            logger.info('{"event": "maintenance_mode_exited"}')

    def require_not_active(self) -> None:
        """Raise if maintenance mode is active (for write guards)."""
        if self._active:
            raise MaintenanceError(
                "maintenance_mode_active",
                "Operation blocked: a backup or restore is in progress.",
            )


# Process-level singleton
_MAINTENANCE = MaintenanceMode()


def get_maintenance_mode() -> MaintenanceMode:
    return _MAINTENANCE


@asynccontextmanager
async def maintenance_context(reason: str = "backup-restore") -> AsyncIterator[None]:
    """Async context manager that enters and exits maintenance mode."""
    mode = get_maintenance_mode()
    await asyncio.to_thread(mode.enter, reason)
    try:
        yield
    finally:
        await asyncio.to_thread(mode.exit)
