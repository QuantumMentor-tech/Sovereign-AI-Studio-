"""
Model profile service — Step 34.
Orchestrates families, variants, profiles, recommendations, and compatibility.
"""
from __future__ import annotations
import json
import logging
from pathlib import Path
from typing import Optional

from sovereign_backend.model_profiles.repository import ModelProfileRepository
from sovereign_backend.model_profiles.models import (
    ProfileCreate, ProfileUpdate, ProfileResponse,
    ModelFamilyCreate, ModelFamilyResponse, ModelVariantResponse,
    ProfileCompatibilityResult, MemoryEstimate, ProfileRecommendation,
)
from sovereign_backend.model_profiles.compatibility import ProfileCompatibilityEvaluator
from sovereign_backend.model_profiles.memory_estimation import estimate_memory
from sovereign_backend.model_profiles.recommendations import generate_recommendation
from sovereign_backend.model_profiles.quantization import detect_from_metadata, QuantizationResult
from sovereign_backend.model_profiles.validation import validate_profile_create

__all__ = ["ModelProfileService"]

logger = logging.getLogger(__name__)


class ModelProfileService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms
        self._repo = ModelProfileRepository(db_path, busy_timeout_ms)
        self._evaluator = ProfileCompatibilityEvaluator(db_path, busy_timeout_ms)

    # ── Families ─────────────────────────────────────────────────────────────

    def create_family(self, req: ModelFamilyCreate) -> ModelFamilyResponse:
        fid = self._repo.create_family(
            project_id=req.project_id,
            name=req.name.strip(),
            description=req.description,
            architecture_hint=req.architecture_hint,
        )
        family = self._repo.get_family(fid)
        return self._family_to_response(family)

    def list_families(self, project_id: str) -> list[ModelFamilyResponse]:
        rows = self._repo.list_families(project_id)
        return [self._family_to_response(r) for r in rows]

    def get_family(self, family_id: str) -> Optional[ModelFamilyResponse]:
        row = self._repo.get_family(family_id)
        return self._family_to_response(row) if row else None

    def assign_variant_to_family(self, model_id: str, family_id: str) -> bool:
        return self._repo.assign_to_family(model_id, family_id)

    # ── Variants ─────────────────────────────────────────────────────────────

    def get_or_create_variant(self, model_id: str) -> ModelVariantResponse:
        """Get variant, auto-creating from metadata if not exists."""
        existing = self._repo.get_variant(model_id)
        if not existing:
            metadata = self._get_model_metadata(model_id)
            safe_name = self._get_model_safe_name(model_id)
            quant_result = detect_from_metadata(metadata, safe_name)
            runtime_compat = []
            if metadata:
                try:
                    runtime_compat = json.loads(metadata.get("runtime_compatibility_json", "[]"))
                except Exception:
                    pass
            self._repo.upsert_variant(
                model_id=model_id,
                quantization=quant_result.quantization,
                quantization_confidence=quant_result.confidence,
                original_label=quant_result.original_label,
                runtime_compatibility=runtime_compat,
            )
            existing = self._repo.get_variant(model_id)
        return self._variant_to_response(existing)

    def update_variant(self, model_id: str, quantization: Optional[str] = None,
                        family_id: Optional[str] = None) -> ModelVariantResponse:
        existing = self._repo.get_variant(model_id)
        if existing:
            updates = {}
            if quantization is not None:
                from sovereign_backend.model_profiles.quantization import normalize_quantization
                normalized_quantization = normalize_quantization(quantization)
                if normalized_quantization == "unknown":
                    raise ValueError("unsupported_quantization")
                updates["quantization"] = normalized_quantization
                updates["quantization_confidence"] = "reported"
                updates["quantization_original_label"] = quantization.strip()
            if family_id is not None:
                updates["family_id"] = family_id
            if updates:
                quant = updates.get("quantization", existing["quantization"])
                conf = updates.get("quantization_confidence", existing["quantization_confidence"])
                fam = updates.get("family_id", existing.get("family_id"))
                self._repo.upsert_variant(
                    model_id=model_id,
                    quantization=quant,
                    quantization_confidence=conf,
                    original_label=updates.get(
                        "quantization_original_label",
                        existing.get("quantization_original_label"),
                    ),
                    family_id=fam,
                    runtime_compatibility=self._decode_runtime_compatibility(existing),
                )
        return self.get_or_create_variant(model_id)

    # ── Profiles ─────────────────────────────────────────────────────────────

    def create_profile(self, model_id: str, req: ProfileCreate) -> ProfileResponse:
        errors = validate_profile_create(req)
        if errors:
            raise ValueError(f"Validation failed: {'; '.join(errors)}")
        pid = self._repo.create_profile(
            model_id=model_id,
            name=req.name.strip(),
            description=req.description,
            runtime_adapter_id=req.runtime_adapter_id,
            compute_mode=req.compute_mode,
            context_size=req.context_size,
            cpu_threads=req.cpu_threads,
            batch_size=req.batch_size,
            gpu_offload_layers=req.gpu_offload_layers,
            memory_map_enabled=req.memory_map_enabled,
            memory_lock_enabled=req.memory_lock_enabled,
            execution_timeout_seconds=req.execution_timeout_seconds,
        )
        return self._profile_to_response(self._repo.get_profile(pid))

    def get_profile(self, profile_id: str) -> Optional[ProfileResponse]:
        row = self._repo.get_profile(profile_id)
        return self._profile_to_response(row) if row else None

    def list_profiles(self, model_id: str, include_archived: bool = False) -> list[ProfileResponse]:
        rows = self._repo.list_profiles(model_id, include_archived)
        return [self._profile_to_response(r) for r in rows]

    def update_profile(self, profile_id: str, req: ProfileUpdate) -> ProfileResponse:
        updates = {k: v for k, v in req.model_dump(exclude={"expected_revision"}).items() if v is not None}
        if req.name is not None:
            updates["name"] = req.name.strip()
        self._repo.update_profile(profile_id, req.expected_revision, **updates)
        return self._profile_to_response(self._repo.get_profile(profile_id))

    def duplicate_profile(self, profile_id: str, new_name: str) -> ProfileResponse:
        normalized_name = new_name.strip()
        if not normalized_name or len(normalized_name) > 100:
            raise ValueError("Profile name must be 1–100 characters")
        new_pid = self._repo.duplicate_profile(profile_id, normalized_name)
        return self._profile_to_response(self._repo.get_profile(new_pid))

    def archive_profile(self, profile_id: str) -> bool:
        return self._repo.archive_profile(profile_id)

    def restore_profile(self, profile_id: str) -> bool:
        return self._repo.restore_profile(profile_id)

    def set_default(self, profile_id: str, expected_revision: int) -> bool:
        return self._repo.set_default(profile_id, expected_revision)

    # ── Compatibility ─────────────────────────────────────────────────────────

    def evaluate_compatibility(
        self,
        profile_id: str,
        hardware_snapshot: Optional[dict] = None,
        adapter_states: Optional[dict] = None,
    ) -> ProfileCompatibilityResult:
        return self._evaluator.evaluate(profile_id, hardware_snapshot, adapter_states)

    # ── Memory estimation ─────────────────────────────────────────────────────

    def estimate_memory(self, model_id: str, context_size: int = 2048) -> MemoryEstimate:
        metadata = self._get_model_metadata(model_id)
        source_info = self._get_source_info(model_id)
        size_bytes = source_info.get("size_bytes") if source_info else None
        package_kind = source_info.get("package_kind", "unknown") if source_info else "unknown"
        return estimate_memory(model_id, size_bytes, package_kind, metadata, context_size)

    # ── Recommendations ───────────────────────────────────────────────────────

    def generate_recommendation(
        self,
        model_id: str,
        hardware_snapshot: Optional[dict] = None,
    ) -> ProfileRecommendation:
        metadata = self._get_model_metadata(model_id)
        source_info = self._get_source_info(model_id)
        size_bytes = source_info.get("size_bytes") if source_info else None
        package_kind = source_info.get("package_kind", "unknown") if source_info else "unknown"

        rec = generate_recommendation(
            model_id=model_id,
            model_size_bytes=size_bytes,
            package_kind=package_kind,
            metadata=metadata,
            hardware_snapshot=hardware_snapshot,
        )

        # Persist the recommendation
        self._repo.save_recommendation(
            model_id=model_id,
            recommendation_json=rec.model_dump(),
            resource_tier=rec.resource_tier,
            expires_at=rec.expires_at,
            recommendation_id=rec.recommendation_id,
        )
        return rec

    def get_recommendations(self, model_id: str) -> list[dict]:
        return self._repo.get_recommendations(model_id)

    # ── Private helpers ───────────────────────────────────────────────────────

    def _get_model_metadata(self, model_id: str) -> Optional[dict]:
        try:
            from sovereign_backend.database.connection import open_connection
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT * FROM sovereign_model_metadata WHERE model_id=?", (model_id,)
                ).fetchone()
            return dict(row) if row else None
        except Exception:
            return None

    def _get_source_info(self, model_id: str) -> Optional[dict]:
        try:
            from sovereign_backend.database.connection import open_connection
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT package_kind, size_bytes FROM sovereign_model_sources "
                    "WHERE model_id=? LIMIT 1",
                    (model_id,),
                ).fetchone()
            return dict(row) if row else None
        except Exception:
            return None

    def _get_model_safe_name(self, model_id: str) -> Optional[str]:
        try:
            from sovereign_backend.database.connection import open_connection
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT safe_name FROM sovereign_model_sources WHERE model_id=? LIMIT 1",
                    (model_id,),
                ).fetchone()
            return row[0] if row else None
        except Exception:
            return None

    def _family_to_response(self, row: dict) -> ModelFamilyResponse:
        return ModelFamilyResponse(
            family_id=row["family_id"],
            project_id=row["project_id"],
            name=row["name"],
            description=row.get("description"),
            architecture_hint=row.get("architecture_hint"),
            parameter_count=row.get("parameter_count"),
            revision=row["revision"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def _variant_to_response(self, row: dict) -> ModelVariantResponse:
        runtime = self._decode_runtime_compatibility(row)
        return ModelVariantResponse(
            variant_id=row["variant_id"],
            family_id=row.get("family_id"),
            model_id=row["model_id"],
            quantization=row["quantization"],
            quantization_original_label=row.get("quantization_original_label"),
            quantization_confidence=row["quantization_confidence"],
            runtime_compatibility=runtime,
            revision=row["revision"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    @staticmethod
    def _decode_runtime_compatibility(row: dict) -> list[str]:
        try:
            value = json.loads(row.get("runtime_compatibility_json", "[]"))
            return value if isinstance(value, list) else []
        except (TypeError, ValueError, json.JSONDecodeError):
            return []

    def _profile_to_response(self, row: Optional[dict]) -> Optional[ProfileResponse]:
        if row is None:
            return None
        return ProfileResponse(
            profile_id=row["profile_id"],
            model_id=row["model_id"],
            name=row["name"],
            description=row.get("description"),
            runtime_adapter_id=row["runtime_adapter_id"],
            compute_mode=row["compute_mode"],
            context_size=row["context_size"],
            cpu_threads=row["cpu_threads"],
            batch_size=row["batch_size"],
            gpu_offload_layers=row["gpu_offload_layers"],
            memory_map_enabled=bool(row["memory_map_enabled"]),
            memory_lock_enabled=bool(row["memory_lock_enabled"]),
            execution_timeout_seconds=row["execution_timeout_seconds"],
            status=row["status"],
            is_default=bool(row["is_default"]),
            revision=row["revision"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            archived_at=row.get("archived_at"),
        )
