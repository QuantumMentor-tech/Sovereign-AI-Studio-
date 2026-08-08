"""
Profile service — Step 26. Orchestrates repository calls via asyncio.to_thread.
"""
from __future__ import annotations
import asyncio
import logging
from pathlib import Path

from sovereign_backend.profile.models import (
    ProfileRecord, ProfileUpdateRequest, ProfileResponse,
)
from sovereign_backend.profile.repository import ProfileRepository

__all__ = ["ProfileService"]

logger = logging.getLogger(__name__)


def _to_response(record: ProfileRecord) -> ProfileResponse:
    return ProfileResponse(
        profile_id=record.profile_id,
        display_name=record.display_name,
        preferred_name=record.preferred_name,
        locale=record.locale,
        time_zone=record.time_zone,
        revision=record.revision,
        updated_at=record.updated_at,
    )


class ProfileService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._repo = ProfileRepository(db_path, busy_timeout_ms)

    async def get_profile(self) -> ProfileResponse:
        record = await asyncio.to_thread(self._repo.ensure_exists)
        return _to_response(record)

    async def update_profile(
        self, req: ProfileUpdateRequest
    ) -> tuple[ProfileResponse | None, bool]:
        """
        Returns (response, conflict).
        conflict=True means expected_revision didn't match.
        """
        # Ensure profile exists before attempting update
        await asyncio.to_thread(self._repo.ensure_exists)
        result = await asyncio.to_thread(
            self._repo.update,
            req.display_name,
            req.preferred_name,
            req.locale,
            req.time_zone,
            req.expected_revision,
        )
        if result is None:
            # Revision conflict — load current
            current = await asyncio.to_thread(self._repo.ensure_exists)
            return _to_response(current), True
        return _to_response(result), False
