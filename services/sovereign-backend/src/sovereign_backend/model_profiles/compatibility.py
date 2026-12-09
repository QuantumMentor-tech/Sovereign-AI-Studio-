"""
Profile compatibility evaluation — Step 34.
Wraps validation.evaluate_compatibility with DB lookups.
"""
from __future__ import annotations
from pathlib import Path
from typing import Optional

from sovereign_backend.model_profiles.models import ProfileCompatibilityResult
from sovereign_backend.model_profiles.validation import evaluate_compatibility

__all__ = ["ProfileCompatibilityEvaluator"]


class ProfileCompatibilityEvaluator:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def evaluate(
        self,
        profile_id: str,
        hardware_snapshot: Optional[dict] = None,
        adapter_states: Optional[dict[str, str]] = None,
    ) -> ProfileCompatibilityResult:
        """Evaluate a profile's compatibility with current hardware."""
        profile = self._get_profile(profile_id)
        if profile is None:
            return ProfileCompatibilityResult(
                profile_id=profile_id,
                model_id="unknown",
                compatibility_state="unknown",
                warnings=["Profile not found."],
            )

        model_id = profile["model_id"]
        metadata = self._get_model_metadata(model_id)
        source_available = self._check_source_availability(model_id)
        adapter_id = profile.get("runtime_adapter_id", "")
        adapter_state = (adapter_states or {}).get(adapter_id)

        return evaluate_compatibility(
            profile_id=profile_id,
            model_id=model_id,
            profile=profile,
            model_metadata=metadata,
            model_source_available=source_available,
            hardware_snapshot=hardware_snapshot,
            adapter_state=adapter_state,
        )

    def _get_profile(self, profile_id: str) -> Optional[dict]:
        try:
            from sovereign_backend.database.connection import open_connection
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT * FROM sovereign_model_profiles WHERE profile_id=?",
                    (profile_id,),
                ).fetchone()
            return dict(row) if row else None
        except Exception:
            return None

    def _get_model_metadata(self, model_id: str) -> Optional[dict]:
        try:
            from sovereign_backend.database.connection import open_connection
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT * FROM sovereign_model_metadata WHERE model_id=?",
                    (model_id,),
                ).fetchone()
            return dict(row) if row else None
        except Exception:
            return None

    def _check_source_availability(self, model_id: str) -> bool:
        try:
            from sovereign_backend.database.connection import open_connection
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT source_path_private, availability_state "
                    "FROM sovereign_model_sources WHERE model_id=? LIMIT 1",
                    (model_id,),
                ).fetchone()
            if row is None:
                return False
            if row[1] == "missing":
                return False
            return Path(row[0]).exists()
        except Exception:
            return False
