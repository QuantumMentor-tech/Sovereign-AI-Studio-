"""
Logical exclusive repository operation locking for Step 54.
"""
from __future__ import annotations

from sovereign_backend.git_tools.models import utc_now_iso
from sovereign_backend.git_tools.repository import GitToolsRepository


class RepositoryLockError(RuntimeError):
    """Raised when a mutating Git operation is already holding the repository lock."""


class RepositoryLockManager:
    def __init__(self, repo: GitToolsRepository) -> None:
        self._repo = repo

    def acquire(self, repository_id: str, owner_operation_id: str) -> None:
        if not self._repo.acquire_lock(repository_id, owner_operation_id, utc_now_iso()):
            raise RepositoryLockError(
                f"Repository '{repository_id}' is currently locked by another Git operation."
            )

    def release(self, repository_id: str, owner_operation_id: str) -> None:
        self._repo.release_lock(repository_id, owner_operation_id)
