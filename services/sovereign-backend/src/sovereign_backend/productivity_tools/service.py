"""
Unified ProductivityToolsService facade for Step 56.
Confined to Step 52 workspace roots; writes flow through Step 52 atomic proposals.
"""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from sovereign_backend.productivity_tools.data import (
    infer_schema_and_profile,
    parse_json_or_jsonl,
    parse_xml_records,
    validate_records_against_rules,
)
from sovereign_backend.productivity_tools.documents import (
    inspect_pdf_metadata,
    parse_docx_file,
    parse_html_file,
    parse_text_or_markdown,
)
from sovereign_backend.productivity_tools.email import evaluate_draft_security, parse_eml_file
from sovereign_backend.productivity_tools.format_detection import detect_format
from sovereign_backend.productivity_tools.format_registry import get_format_capability, list_format_capabilities
from sovereign_backend.productivity_tools.limits import MAX_TRANSFORMATION_OUTPUT_BYTES
from sovereign_backend.productivity_tools.models import utc_now_iso
from sovereign_backend.productivity_tools.repository import ProductivityToolsRepository
from sovereign_backend.productivity_tools.spreadsheets import parse_csv_or_tsv, parse_xlsx_file, serialize_safe_csv
from sovereign_backend.workspace_tools.path_policy import resolve_confined_path
from sovereign_backend.workspace_tools.protected_files import is_protected_relative_path


class ProductivityToolsService:
    def __init__(self, db_path: str | Path, *, workspace_tools_service: Any) -> None:
        self.repo = ProductivityToolsRepository(db_path)
        self.workspace_tools = workspace_tools_service

    def list_formats(self) -> list[dict[str, Any]]:
        return [f.to_sanitized_dict() for f in list_format_capabilities()]

    def get_format(self, format_id: str) -> dict[str, Any] | None:
        f = get_format_capability(format_id)
        return f.to_sanitized_dict() if f else None

    def _read_confined_file(self, workspace_root_id: str, relative_path: str) -> tuple[str, bytes]:
        ws_root = self.workspace_tools.roots.require_active_root(workspace_root_id)
        norm_rel, full_path = resolve_confined_path(ws_root.private_canonical_path, relative_path)
        if is_protected_relative_path(norm_rel):
            raise PermissionError(f"Protected file '{norm_rel}' cannot be inspected by productivity tools.")
        if not full_path.exists() or not full_path.is_file():
            raise FileNotFoundError(f"File '{norm_rel}' not found in workspace.")
        return norm_rel, full_path.read_bytes()

    def inspect_workspace_file(self, *, workspace_root_id: str, relative_path: str) -> dict[str, Any]:
        norm_rel, data = self._read_confined_file(workspace_root_id, relative_path)
        safe_name = norm_rel.split("/")[-1]
        det = detect_format(filename=safe_name, data=data)
        if not det.format_match or det.capability_state in {"invalid", "unavailable"}:
            return {
                "detection": det.to_sanitized_dict(),
                "category": "blocked",
                "record": None,
            }

        now = utc_now_iso()
        fmt = det.detected_format
        if fmt in {"txt", "md", "html", "docx", "pdf"}:
            if fmt in {"txt", "md"}:
                parsed = parse_text_or_markdown(data=data, fmt=fmt, safe_filename=safe_name)
            elif fmt == "html":
                parsed = parse_html_file(data=data, safe_filename=safe_name)
            elif fmt == "docx":
                parsed = parse_docx_file(data=data, safe_filename=safe_name)
            else:
                parsed = inspect_pdf_metadata(data=data, safe_filename=safe_name)
            rec = {
                "document_id": f"pdoc_{uuid.uuid4().hex[:12]}",
                "workspace_root_id": workspace_root_id,
                "safe_filename": safe_name,
                "declared_format": det.declared_format,
                "detected_format": det.detected_format,
                "capability_state": det.capability_state,
                **parsed,
                "created_at": now,
                "updated_at": now,
            }
            self.repo.save_document(rec)
            return {"detection": det.to_sanitized_dict(), "category": "document", "record": rec}

        if fmt in {"csv", "tsv", "xlsx"}:
            parsed = (
                parse_csv_or_tsv(data=data, fmt=fmt, safe_filename=safe_name)
                if fmt in {"csv", "tsv"}
                else parse_xlsx_file(data=data, safe_filename=safe_name)
            )
            rec = {
                "workbook_id": f"psht_{uuid.uuid4().hex[:12]}",
                "workspace_root_id": workspace_root_id,
                **parsed,
                "created_at": now,
                "updated_at": now,
            }
            self.repo.save_spreadsheet(rec)
            return {"detection": det.to_sanitized_dict(), "category": "spreadsheet", "record": rec}

        if fmt == "eml":
            parsed = parse_eml_file(data=data, safe_filename=safe_name)
            rec = {
                "email_message_id": f"peml_{uuid.uuid4().hex[:12]}",
                "workspace_root_id": workspace_root_id,
                **parsed,
                "created_at": now,
            }
            self.repo.save_email_message(rec)
            return {"detection": det.to_sanitized_dict(), "category": "email", "record": rec}

        # Structured data: json, jsonl, xml
        if fmt in {"json", "jsonl"}:
            records, warns, digest = parse_json_or_jsonl(data=data, fmt=fmt)
        else:
            records, warns, digest = parse_xml_records(data=data)
        prof = infer_schema_and_profile(records)
        rec = {
            "profile_id": f"pdat_{uuid.uuid4().hex[:12]}",
            "workspace_root_id": workspace_root_id,
            "safe_filename": safe_name,
            "format": fmt,
            **prof,
            "validation_warnings": warns,
            "content_digest": digest,
            "profile_revision": 1,
            "created_at": now,
        }
        self.repo.save_data_profile(rec)
        return {"detection": det.to_sanitized_dict(), "category": "data", "record": rec}

    def create_email_draft(
        self,
        *,
        to: list[str],
        subject: str,
        plain_text_body: str,
        cc: list[str] | None = None,
        bcc: list[str] | None = None,
        in_reply_to: str | None = None,
        references: list[str] | None = None,
    ) -> dict[str, Any]:
        cc_list = cc or []
        bcc_list = bcc or []
        warnings = evaluate_draft_security(
            subject=subject,
            plain_text_body=plain_text_body,
            to=to,
            cc=cc_list,
            bcc=bcc_list,
        )
        now = utc_now_iso()
        rec = {
            "draft_id": f"edraft_{uuid.uuid4().hex[:12]}",
            "in_reply_to": in_reply_to,
            "references": references or [],
            "to": to,
            "cc": cc_list,
            "bcc": bcc_list,
            "subject": subject[:500],
            "plain_text_body": plain_text_body[:50_000],
            "html_body": None,
            "attachment_references": [],
            "security_warnings": warnings,
            "status": "draft",
            "revision": 1,
            "created_at": now,
            "updated_at": now,
        }
        self.repo.save_email_draft(rec)
        return rec

    def update_email_draft(
        self,
        *,
        draft_id: str,
        expected_revision: int,
        to: list[str],
        cc: list[str],
        bcc: list[str],
        subject: str,
        plain_text_body: str,
    ) -> dict[str, Any]:
        warnings = evaluate_draft_security(
            subject=subject,
            plain_text_body=plain_text_body,
            to=to,
            cc=cc,
            bcc=bcc,
        )
        return self.repo.update_email_draft(
            draft_id,
            expected_revision=expected_revision,
            updates={
                "to": to,
                "cc": cc,
                "bcc": bcc,
                "subject": subject[:500],
                "plain_text_body": plain_text_body[:50_000],
                "security_warnings": warnings,
                "updated_at": utc_now_iso(),
            },
        )

    def propose_safe_csv_export(
        self,
        *,
        workspace_root_id: str,
        target_relative_path: str,
        rows: list[list[str]],
        delimiter: str = ",",
    ) -> dict[str, Any]:
        csv_text, neutralized = serialize_safe_csv(rows, delimiter=delimiter)
        raw = csv_text.encode("utf-8")
        if len(raw) > MAX_TRANSFORMATION_OUTPUT_BYTES:
            raise ValueError("Transformation output exceeds maximum size.")
        now = utc_now_iso()
        exp = (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat()
        warnings = ["csv_formula_cells_neutralized"] if neutralized > 0 else []
        rec = {
            "transformation_id": f"ptrn_{uuid.uuid4().hex[:12]}",
            "workspace_root_id": workspace_root_id,
            "target_relative_path": target_relative_path,
            "category": "spreadsheet",
            "target_format": "tsv" if delimiter == "\t" else "csv",
            "operations": [{"op": "safe-csv-export", "neutralized_cells": neutralized}],
            "safe_preview": {"text_excerpt": csv_text[:2000], "row_count": len(rows)},
            "content_digest": hashlib.sha256(raw).hexdigest(),
            "estimated_output_size": len(raw),
            "warnings": warnings,
            "state": "awaiting-approval",
            "workspace_proposal_id": None,
            "expires_at": exp,
            "revision": 1,
            "created_at": now,
            "updated_at": now,
        }
        self.repo.save_transformation(rec)
        return rec

    def approve_transformation(
        self,
        *,
        transformation_id: str,
        expected_revision: int,
    ) -> dict[str, Any]:
        tr = self.repo.get_transformation(transformation_id)
        if tr is None:
            raise LookupError(f"Transformation '{transformation_id}' not found.")
        if tr["state"] != "awaiting-approval":
            raise ValueError(f"Transformation '{transformation_id}' is in state '{tr['state']}'.")

        # Hand off write to Step 52 workspace proposal (never overwrites directly)
        ws_prop = self.workspace_tools.proposals.propose_create_text(
            workspace_root_id=tr["workspace_root_id"],
            relative_path=tr["target_relative_path"],
            content=tr["safe_preview"].get("text_excerpt", ""),
        )
        return self.repo.update_transformation_state(
            transformation_id,
            state="approved",
            expected_revision=expected_revision,
            updated_at=utc_now_iso(),
            workspace_proposal_id=ws_prop.change_proposal_id,
        )

    def reject_transformation(self, *, transformation_id: str, expected_revision: int) -> dict[str, Any]:
        return self.repo.update_transformation_state(
            transformation_id,
            state="rejected",
            expected_revision=expected_revision,
            updated_at=utc_now_iso(),
        )

    def validate_data_records(self, *, records: list[dict[str, Any]], rules: list[dict[str, Any]]) -> dict[str, Any]:
        return validate_records_against_rules(records=records, rules=rules)
