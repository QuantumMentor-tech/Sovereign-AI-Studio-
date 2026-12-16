"""
Sanitized .sovknowledge archive export for Step 61.
Includes manifest.json, collection.json, sources.json, revisions.json,
sections.jsonl, tables.jsonl, and checksums.json.
Never includes original files, private paths, or credentials.
"""
from __future__ import annotations

import hashlib
import io
import json
import zipfile
from typing import Any

from sovereign_backend.knowledge.models import KNOWLEDGE_POLICY_VERSION, utc_now_iso


def build_sovknowledge_archive(
    *,
    collection: dict[str, Any],
    sources: list[dict[str, Any]],
    revisions: list[dict[str, Any]],
    sections: list[dict[str, Any]],
    tables: list[dict[str, Any]],
) -> tuple[bytes, str]:
    sanitized_sources = [
        {k: v for k, v in s.items() if k != "source_ref_token"}
        for s in sources
        if s.get("status") not in {"removed", "deleted"}
    ]
    files: dict[str, bytes] = {
        "collection.json": json.dumps(collection, indent=2, sort_keys=True).encode("utf-8"),
        "sources.json": json.dumps(sanitized_sources, indent=2, sort_keys=True).encode("utf-8"),
        "revisions.json": json.dumps(revisions, indent=2, sort_keys=True).encode("utf-8"),
        "sections.jsonl": "\n".join(json.dumps(sec, sort_keys=True) for sec in sections).encode("utf-8"),
        "tables.jsonl": "\n".join(json.dumps(tbl, sort_keys=True) for tbl in tables).encode("utf-8"),
    }
    checksums = {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}
    manifest = {
        "format": "sovknowledge",
        "policy_version": KNOWLEDGE_POLICY_VERSION,
        "exported_at": utc_now_iso(),
        "knowledge_collection_id": collection["knowledge_collection_id"],
        "source_count": len(sanitized_sources),
        "section_count": len(sections),
        "table_count": len(tables),
    }
    files["manifest.json"] = json.dumps(manifest, indent=2, sort_keys=True).encode("utf-8")
    files["checksums.json"] = json.dumps(checksums, indent=2, sort_keys=True).encode("utf-8")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in files.items():
            zf.writestr(name, data)
    archive_bytes = buf.getvalue()
    return archive_bytes, hashlib.sha256(archive_bytes).hexdigest()
