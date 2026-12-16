"""
Bounded table extraction for Step 61 (never evaluates spreadsheet formulas).
"""
from __future__ import annotations

import json
from typing import Any

from sovereign_backend.knowledge.ingestion.models import ParsedDocument
from sovereign_backend.knowledge.models import MAX_SPREADSHEET_COLS, MAX_SPREADSHEET_ROWS, MAX_TABLES_PER_SOURCE
from sovereign_backend.knowledge.source_digests import compute_normalized_text_digest


def extract_tables(doc: ParsedDocument) -> list[dict[str, Any]]:
    tables: list[dict[str, Any]] = []
    for t_idx, tbl in enumerate(doc.tables[:MAX_TABLES_PER_SOURCE]):
        headers = [str(h)[:200] for h in tbl.headers[:MAX_SPREADSHEET_COLS]]
        bounded_rows = [
            [str(c)[:2000] for c in r[:MAX_SPREADSHEET_COLS]]
            for r in tbl.rows[:MAX_SPREADSHEET_ROWS]
        ]
        formula_flags = [
            any(str(c).startswith("=") for c in r)
            for r in bounded_rows
        ]
        preview = bounded_rows[:10]
        digest = compute_normalized_text_digest(json.dumps({"headers": headers, "rows": bounded_rows}, sort_keys=True))
        tables.append({
            "table_index": t_idx,
            "title": (tbl.title or f"Table {t_idx + 1}")[:200],
            "column_headers": headers,
            "row_count": len(bounded_rows),
            "column_count": max(len(headers), max((len(r) for r in bounded_rows), default=0)),
            "preview_rows": preview,
            "rows": bounded_rows,
            "formula_flags": formula_flags,
            "source_locator": tbl.locator,
            "content_digest": digest,
        })
    return tables
