"""
Service layer for Step 61: Local Document Ingestion and Knowledge Collections.
"""
from __future__ import annotations

import base64
import logging
from pathlib import Path
from typing import Any

from sovereign_backend.knowledge.collections import (
    validate_collection_name,
    validate_collection_scope,
)
from sovereign_backend.knowledge.duplicates import detect_duplicate_state
from sovereign_backend.knowledge.export import build_sovknowledge_archive
from sovereign_backend.knowledge.ingestion.cancellation import IngestionCancelledError
from sovereign_backend.knowledge.ingestion.coordinator import execute_ingestion_pipeline
from sovereign_backend.knowledge.ingestion.recovery import recover_interrupted_jobs
from sovereign_backend.knowledge.ingestion.state_machine import validate_job_transition
from sovereign_backend.knowledge.models import TERMINAL_INGESTION_STATES
from sovereign_backend.knowledge.repository import KnowledgeRepository
from sovereign_backend.knowledge.revisions import should_reingest
from sovereign_backend.knowledge.source_digests import compute_bytes_digest
from sovereign_backend.knowledge.source_registry import check_collection_source_capacity
from sovereign_backend.knowledge.source_validation import (
    SourceValidationError,
    detect_format,
    validate_source_bytes,
    validate_source_type,
)

logger = logging.getLogger(__name__)


class KnowledgeService:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.repo = KnowledgeRepository(self.db_path)

    def recover_on_startup(self) -> int:
        return recover_interrupted_jobs(self.repo)

    # ── Collections ──────────────────────────────────────────────────────────

    def create_collection(
        self,
        *,
        name: str,
        description: str = "",
        scope: str = "project",
        project_id: str | None = None,
        workspace_id: str | None = None,
    ) -> dict[str, Any]:
        self.repo.ensure_policy_version()
        clean_name = validate_collection_name(name)
        clean_scope, clean_proj, clean_ws = validate_collection_scope(
            scope=scope, project_id=project_id, workspace_id=workspace_id
        )
        col = self.repo.create_collection(
            name=clean_name,
            description=(description or "").strip(),
            scope=clean_scope,
            project_id=clean_proj,
            workspace_id=clean_ws,
        )
        logger.info('{"event": "knowledge collection created", "collection_id": "%s"}', col["knowledge_collection_id"])
        return col

    def get_collection(self, collection_id: str) -> dict[str, Any] | None:
        return self.repo.get_collection(collection_id)

    def list_collections(self, **filters: Any) -> list[dict[str, Any]]:
        return self.repo.list_collections(**filters)

    def update_collection(self, collection_id: str, **fields: Any) -> dict[str, Any]:
        if "name" in fields and fields["name"] is not None:
            fields["name"] = validate_collection_name(fields["name"])
        return self.repo.update_collection(collection_id, **fields)

    def archive_collection(self, collection_id: str) -> dict[str, Any]:
        col = self.repo.update_collection(collection_id, status="archived")
        logger.info('{"event": "knowledge collection archived", "collection_id": "%s"}', collection_id)
        return col

    def restore_collection(self, collection_id: str) -> dict[str, Any]:
        return self.repo.update_collection(collection_id, status="active")

    def delete_collection(self, collection_id: str, *, confirm: bool = False) -> dict[str, Any]:
        if not confirm:
            raise ValueError("Explicit confirmation is required to delete a knowledge collection.")
        col = self.repo.get_collection(collection_id)
        if col is None:
            raise KeyError(f"Collection '{collection_id}' not found.")
        logger.info('{"event": "collection deletion started", "collection_id": "%s"}', collection_id)
        self.repo.delete_collection_content(collection_id)
        logger.info('{"event": "collection deleted", "collection_id": "%s"}', collection_id)
        return self.repo.get_collection(collection_id)  # type: ignore[return-value]

    # ── Sources ──────────────────────────────────────────────────────────────

    def register_source(
        self,
        *,
        collection_id: str,
        source_type: str,
        safe_name: str,
        content_bytes: bytes,
        declared_format: str | None = None,
        source_ref_token: str | None = None,
    ) -> dict[str, Any]:
        col = self.repo.get_collection(collection_id)
        if col is None:
            raise KeyError(f"Collection '{collection_id}' not found.")
        if col["status"] != "active":
            raise PermissionError(f"Collection '{collection_id}' is '{col['status']}' and cannot accept new sources.")

        existing = self.repo.list_sources(collection_id)
        check_collection_source_capacity(len(existing))

        clean_type = validate_source_type(source_type)
        fmt = detect_format(safe_name, declared_format)
        digest = compute_bytes_digest(content_bytes)
        dup_state, _ = detect_duplicate_state(
            source_digest=digest,
            safe_name=safe_name,
            size_bytes=len(content_bytes),
            existing_sources=existing,
        )
        val = validate_source_bytes(safe_name=safe_name, detected_format=fmt, raw_bytes=content_bytes)
        if not val["valid"]:
            raise SourceValidationError("; ".join(val["errors"]))

        src = self.repo.create_source(
            knowledge_collection_id=collection_id,
            project_id=col["project_id"],
            workspace_id=col["workspace_id"],
            source_type=clean_type,
            safe_name=safe_name,
            detected_format=fmt,
            size_bytes=len(content_bytes),
            source_digest=digest,
            status="ready",
            duplicate_state=dup_state,
            has_credentials=val["has_credentials"],
            source_ref_token=source_ref_token,
        )
        validation = self.repo.record_validation(
            source_id=src["source_id"],
            detected_format=fmt,
            valid=val["valid"],
            active_content_blocked=val["active_content_blocked"],
            has_credentials=val["has_credentials"],
            warnings=val["warnings"],
            errors=val["errors"],
        )
        logger.info('{"event": "source registered", "source_id": "%s"}', src["source_id"])
        return {"source": src, "validation": validation}

    def get_source(self, source_id: str) -> dict[str, Any] | None:
        return self.repo.get_source(source_id)

    def list_sources(self, collection_id: str, *, status: str | None = None) -> list[dict[str, Any]]:
        return self.repo.list_sources(collection_id, status=status)

    def validate_source(self, source_id: str, *, content_bytes: bytes) -> dict[str, Any]:
        src = self.repo.get_source(source_id)
        if src is None:
            raise KeyError(f"Source '{source_id}' not found.")
        val = validate_source_bytes(
            safe_name=src["safe_name"],
            detected_format=src["detected_format"],
            raw_bytes=content_bytes,
        )
        rec = self.repo.record_validation(
            source_id=source_id,
            detected_format=src["detected_format"],
            valid=val["valid"],
            active_content_blocked=val["active_content_blocked"],
            has_credentials=val["has_credentials"],
            warnings=val["warnings"],
            errors=val["errors"],
        )
        logger.info('{"event": "source validated", "source_id": "%s"}', source_id)
        return rec

    # ── Ingestion & Re-ingestion ─────────────────────────────────────────────

    def ingest_source(self, source_id: str, *, content_bytes: bytes, simulate_cancel: bool = False) -> dict[str, Any]:
        src = self.repo.get_source(source_id)
        if src is None:
            raise KeyError(f"Source '{source_id}' not found.")
        col = self.repo.get_collection(src["knowledge_collection_id"])
        if col is None or col["status"] != "active":
            raise PermissionError("Collection is not active.")

        digest = compute_bytes_digest(content_bytes)
        rev = self.repo.create_revision(
            source_id=source_id,
            knowledge_collection_id=src["knowledge_collection_id"],
            source_digest=digest,
            format=src["detected_format"],
            size_bytes=len(content_bytes),
        )
        job = self.repo.create_job(
            collection_id=src["knowledge_collection_id"],
            source_id=source_id,
            revision_id=rev["source_revision_id"],
        )
        logger.info('{"event": "ingestion started", "job_id": "%s"}', job["job_id"])

        try:
            for st in ("validating", "parsing", "normalizing", "extracting"):
                validate_job_transition(job["state"], st)
                job = self.repo.update_job(job["job_id"], state=st, current_stage=st)

            def _is_cancelled() -> bool:
                latest = self.repo.get_job(job["job_id"])
                return bool(simulate_cancel or (latest and latest["cancel_requested"]))

            result = execute_ingestion_pipeline(
                safe_name=src["safe_name"],
                fmt=src["detected_format"],
                raw_bytes=content_bytes,
                cancel_check=_is_cancelled,
            )

            validate_job_transition(job["state"], "persisting")
            job = self.repo.update_job(
                job["job_id"],
                state="persisting",
                current_stage="persisting",
                sections_extracted=len(result["sections"]),
                tables_extracted=len(result["tables"]),
                warnings=result["warnings"],
            )
            final_rev = self.repo.persist_ingestion_artifacts(
                source_id=source_id,
                revision_id=rev["source_revision_id"],
                collection_id=src["knowledge_collection_id"],
                prior_revision_id=src.get("active_revision_id"),
                doc_payload=result,
            )
            validate_job_transition(job["state"], "finalizing")
            job = self.repo.update_job(job["job_id"], state="finalizing", current_stage="finalizing")
            validate_job_transition(job["state"], "completed")
            job = self.repo.update_job(job["job_id"], state="completed", current_stage="completed", event_message="Ingestion completed")
            logger.info('{"event": "ingestion completed", "job_id": "%s"}', job["job_id"])
            return {"job": job, "revision": final_rev, "source": self.repo.get_source(source_id)}

        except IngestionCancelledError as exc:
            self.repo.cleanup_incomplete_revision(rev["source_revision_id"])
            job = self.repo.update_job(job["job_id"], state="cancelled", current_stage="cancelled", error_message=str(exc), cancel_requested=True)
            logger.info('{"event": "ingestion cancelled", "job_id": "%s"}', job["job_id"])
            return {"job": job, "revision": None, "source": self.repo.get_source(source_id)}
        except Exception as exc:
            self.repo.cleanup_incomplete_revision(rev["source_revision_id"])
            self.repo.update_job(job["job_id"], state="failed", current_stage="failed", error_message=str(exc))
            raise

    def reingest_source(self, source_id: str, *, content_bytes: bytes) -> dict[str, Any]:
        src = self.repo.get_source(source_id)
        if src is None:
            raise KeyError(f"Source '{source_id}' not found.")
        new_digest = compute_bytes_digest(content_bytes)
        active_rev = self.repo.get_revision(src["active_revision_id"]) if src.get("active_revision_id") else None
        if not should_reingest(
            active_source_digest=active_rev["source_digest"] if active_rev else None,
            new_source_digest=new_digest,
            active_normalization_version=active_rev["normalization_version"] if active_rev else None,
        ):
            return {"changed": False, "revision": active_rev, "source": src}
        res = self.ingest_source(source_id, content_bytes=content_bytes)
        logger.info('{"event": "source reingested", "source_id": "%s"}', source_id)
        return {"changed": True, **res}

    def remove_source(self, source_id: str) -> dict[str, Any]:
        src = self.repo.remove_source_content(source_id)
        logger.info('{"event": "source removed", "source_id": "%s"}', source_id)
        return src

    # ── Revisions, Sections, Tables, Jobs, Export ────────────────────────────

    def list_revisions(self, source_id: str) -> list[dict[str, Any]]:
        return self.repo.list_revisions(source_id)

    def get_revision(self, revision_id: str) -> dict[str, Any] | None:
        return self.repo.get_revision(revision_id)

    def list_sections(self, revision_id: str) -> list[dict[str, Any]]:
        return self.repo.list_sections(revision_id)

    def list_tables(self, revision_id: str) -> list[dict[str, Any]]:
        return self.repo.list_tables(revision_id)

    def list_jobs(self, **filters: Any) -> list[dict[str, Any]]:
        return self.repo.list_jobs(**filters)

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        return self.repo.get_job(job_id)

    def cancel_job(self, job_id: str) -> dict[str, Any]:
        job = self.repo.get_job(job_id)
        if job is None:
            raise KeyError(f"Job '{job_id}' not found.")
        if job["state"] in TERMINAL_INGESTION_STATES:
            raise ValueError(f"Cannot cancel job in terminal state '{job['state']}'.")
        self.repo.cleanup_incomplete_revision(job["source_revision_id"])
        updated = self.repo.update_job(job_id, state="cancelled", current_stage="cancelled", cancel_requested=True, event_message="Cancelled by user")
        logger.info('{"event": "ingestion cancelled", "job_id": "%s"}', job_id)
        return updated

    def export_collection(self, collection_id: str) -> dict[str, Any]:
        col = self.repo.get_collection(collection_id)
        if col is None:
            raise KeyError(f"Collection '{collection_id}' not found.")
        sources = self.repo.list_sources(collection_id)
        revisions = self.repo.list_collection_revisions(collection_id)
        sections = self.repo.list_collection_sections(collection_id)
        tables = self.repo.list_collection_tables(collection_id)
        archive_bytes, digest = build_sovknowledge_archive(
            collection=col,
            sources=sources,
            revisions=revisions,
            sections=sections,
            tables=tables,
        )
        rec = self.repo.record_export(
            collection_id=collection_id,
            export_format="sovknowledge",
            source_count=len(sources),
            section_count=len(sections),
            table_count=len(tables),
            content_digest=digest,
        )
        logger.info('{"event": "collection exported", "collection_id": "%s"}', collection_id)
        return {
            "record": rec,
            "archive_base64": base64.b64encode(archive_bytes).decode("ascii"),
            "content_digest": digest,
        }
