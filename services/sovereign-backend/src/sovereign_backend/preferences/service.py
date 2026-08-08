"""
Preferences service — Step 26.
"""
from __future__ import annotations
import asyncio
import logging
from pathlib import Path

from sovereign_backend.preferences.models import (
    PreferencesRecord, PreferencesPatchRequest, PreferencesResponse,
)
from sovereign_backend.preferences.repository import PreferencesRepository

__all__ = ["PreferencesService"]

logger = logging.getLogger(__name__)

_SENTINEL = object()


def _to_response(record: PreferencesRecord) -> PreferencesResponse:
    return PreferencesResponse(
        preferences_id=record.preferences_id,
        onboarding_completed=record.onboarding_completed,
        sidebar_collapsed=record.sidebar_collapsed,
        restore_last_route=record.restore_last_route,
        last_route_id=record.last_route_id,
        motion_preference=record.motion_preference,
        revision=record.revision,
        updated_at=record.updated_at,
    )


class PreferencesService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._repo = PreferencesRepository(db_path, busy_timeout_ms)

    async def get_preferences(self) -> PreferencesResponse:
        record = await asyncio.to_thread(self._repo.ensure_exists)
        return _to_response(record)

    async def patch_preferences(
        self, req: PreferencesPatchRequest
    ) -> tuple[PreferencesResponse, bool]:
        """Returns (response, conflict). conflict=True if revision mismatch."""
        # Ensure preferences exist before patching
        await asyncio.to_thread(self._repo.ensure_exists)

        # Determine last_route_id: use sentinel to distinguish "not provided" from None
        route_val = req.last_route_id if req.last_route_id is not None else (
            None if "last_route_id" in req.model_fields_set else ...  # type: ignore[misc]
        )

        result = await asyncio.to_thread(
            self._repo.patch,
            req.expected_revision,
            req.onboarding_completed,
            req.sidebar_collapsed,
            req.restore_last_route,
            route_val,  # type: ignore[arg-type]
            req.motion_preference,
        )
        if result is None:
            current = await asyncio.to_thread(self._repo.ensure_exists)
            return _to_response(current), True
        return _to_response(result), False
