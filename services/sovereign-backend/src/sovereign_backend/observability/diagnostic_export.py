"""
Sanitized `.sovdiagnostic` package builder for Step 50.
Excludes prompts, responses, credentials, private paths, raw logs, and hardware serials.
"""
from __future__ import annotations

import hashlib
import io
import json
import zipfile
from dataclasses import asdict
from typing import Any

from sovereign_backend.observability.context import new_uuid4
from sovereign_backend.observability.models import DiagnosticExportRecord, utc_now_iso
from sovereign_backend.observability.redaction import inspect_and_redact_text
from sovereign_backend.observability.repository import ObservabilityRepository


class DiagnosticExportService:
    def __init__(self, repo: ObservabilityRepository) -> None:
        self._repo = repo

    def build_sanitized_package(
        self,
        *,
        limit: int = 50,
    ) -> tuple[DiagnosticExportRecord, bytes]:
        traces = self._repo.list_task_history(limit=min(limit, 100))
        all_decisions: list[dict[str, Any]] = []
        all_transitions: list[dict[str, Any]] = []
        for tr in traces:
            for d in self._repo.list_decision_traces(tr.trace_id):
                all_decisions.append(asdict(d))
            for st in self._repo.list_state_transitions(tr.trace_id):
                all_transitions.append(asdict(st))

        perf_rows = [asdict(m) for m in self._repo.list_metrics(limit=200)]

        sections: dict[str, Any] = {
            "task-history.json": [asdict(t) for t in traces],
            "decision-traces.json": all_decisions,
            "state-transitions.json": all_transitions,
            "health-summary.json": {"status": "ok", "trace_count": len(traces)},
            "performance-summary.json": {"samples": perf_rows},
            "environment-summary.json": {"format_version": "1.0", "local_only": True},
        }

        checksums: dict[str, str] = {}
        serialized_files: dict[str, bytes] = {}
        for name, payload in sections.items():
            raw_json = json.dumps(payload, indent=2, sort_keys=True)
            inspect_and_redact_text(raw_json, reject_on_secret=True)
            data = raw_json.encode("utf-8")
            serialized_files[name] = data
            checksums[name] = hashlib.sha256(data).hexdigest()

        manifest = {
            "format_version": "1.0",
            "file_extension": ".sovdiagnostic",
            "created_at": utc_now_iso(),
            "included_sections": list(sections.keys()),
            "excludes": [
                "prompts",
                "responses",
                "credentials",
                "private_paths",
                "raw_logs",
                "hardware_serials",
            ],
        }
        manifest_bytes = json.dumps(manifest, indent=2, sort_keys=True).encode("utf-8")
        checksums_bytes = json.dumps(checksums, indent=2, sort_keys=True).encode("utf-8")

        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("manifest.json", manifest_bytes)
            for name, data in serialized_files.items():
                zf.writestr(name, data)
            zf.writestr("checksums.json", checksums_bytes)

        archive_bytes = buf.getvalue()
        record = DiagnosticExportRecord(
            export_id=new_uuid4(),
            format_version="1.0",
            file_extension=".sovdiagnostic",
            included_sections_json=json.dumps(list(sections.keys())),
            manifest_sha256=hashlib.sha256(manifest_bytes).hexdigest(),
            record_count=len(traces) + len(all_decisions) + len(all_transitions),
            created_at=utc_now_iso(),
        )
        self._repo.record_diagnostic_export(record)
        return record, archive_bytes
