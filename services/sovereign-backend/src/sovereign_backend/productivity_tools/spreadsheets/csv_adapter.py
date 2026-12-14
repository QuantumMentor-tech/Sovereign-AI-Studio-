"""
Bounded CSV and TSV parser and safe formula-neutralized exporter for Step 56.
"""
from __future__ import annotations

import csv
import hashlib
import io
from typing import Any

from sovereign_backend.productivity_tools.limits import (
    MAX_COLUMNS_PER_WORKSHEET,
    MAX_PREVIEW_COLUMNS,
    MAX_PREVIEW_ROWS,
    MAX_ROWS_PER_WORKSHEET,
    MAX_SPREADSHEET_INPUT_BYTES,
)
from sovereign_backend.productivity_tools.spreadsheets.formula_policy import (
    inspect_formula_risks,
    neutralize_csv_formula_cell,
)


def parse_csv_or_tsv(*, data: bytes, fmt: str, safe_filename: str) -> dict[str, Any]:
    if len(data) > MAX_SPREADSHEET_INPUT_BYTES:
        raise ValueError(f"Spreadsheet exceeds maximum input size ({MAX_SPREADSHEET_INPUT_BYTES} bytes).")
    if b"\x00" in data:
        raise ValueError("NUL bytes are prohibited in CSV/TSV files.")

    text = data.decode("utf-8", errors="strict")
    delimiter = "\t" if fmt == "tsv" else ","
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)

    rows: list[list[str]] = []
    warnings: list[str] = []
    formula_count = 0
    max_cols = 0

    for idx, row in enumerate(reader):
        if idx >= MAX_ROWS_PER_WORKSHEET:
            warnings.append("row_limit_reached")
            break
        if len(row) > MAX_COLUMNS_PER_WORKSHEET:
            raise ValueError(f"Row {idx + 1} exceeds maximum column limit ({MAX_COLUMNS_PER_WORKSHEET}).")
        max_cols = max(max_cols, len(row))
        if len(rows) < MAX_PREVIEW_ROWS:
            preview_row = []
            for cell in row[:MAX_PREVIEW_COLUMNS]:
                if cell.startswith("="):
                    formula_count += 1
                    warnings.extend(inspect_formula_risks(cell))
                preview_row.append(cell[:500])
            rows.append(preview_row)

    return {
        "format": fmt,
        "safe_filename": safe_filename,
        "worksheet_count": 1,
        "formula_count": formula_count,
        "external_link_count": 0,
        "macro_state": "none",
        "calculation_state": "never-evaluated",
        "content_digest": hashlib.sha256(data).hexdigest(),
        "warnings": sorted(set(warnings)),
        "worksheets": [
            {
                "worksheet_id": "sheet_1",
                "name": safe_filename,
                "row_count": len(rows),
                "column_count": max_cols,
                "hidden": False,
                "formula_count": formula_count,
                "preview_rows": rows[:50],
            }
        ],
    }


def serialize_safe_csv(rows: list[list[str]], *, delimiter: str = ",") -> tuple[str, int]:
    """
    Serializes rows to CSV/TSV while neutralizing formula-injection cells.
    Returns (csv_text, neutralized_cell_count).
    """
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=delimiter, lineterminator="\n")
    neutralized = 0
    for row in rows:
        safe_row: list[str] = []
        for cell in row:
            val, changed = neutralize_csv_formula_cell(str(cell))
            if changed:
                neutralized += 1
            safe_row.append(val)
        writer.writerow(safe_row)
    return buf.getvalue(), neutralized
