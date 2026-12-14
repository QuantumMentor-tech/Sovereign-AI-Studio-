"""
Structured, non-arbitrary tabular transformation plans for Step 56.
Blocks arbitrary Python, JavaScript, SQL, or formula expressions.
"""
from __future__ import annotations

from typing import Any

ALLOWED_TABULAR_OPERATIONS: frozenset[str] = frozenset({
    "select-columns",
    "rename-columns",
    "filter-rows",
    "sort-rows",
    "deduplicate-rows",
    "normalize-whitespace",
})


def apply_structured_tabular_plan(
    *,
    headers: list[str],
    rows: list[list[str]],
    operations: list[dict[str, Any]],
) -> tuple[list[str], list[list[str]]]:
    cur_headers = list(headers)
    cur_rows = [list(r) for r in rows]

    for op in operations:
        kind = str(op.get("op", ""))
        if kind not in ALLOWED_TABULAR_OPERATIONS:
            raise ValueError(f"Unsupported or arbitrary transformation operation '{kind}'.")

        if kind == "select-columns":
            cols = [str(c) for c in op.get("columns", [])]
            indices = [cur_headers.index(c) for c in cols if c in cur_headers]
            cur_headers = [cur_headers[i] for i in indices]
            cur_rows = [[r[i] if i < len(r) else "" for i in indices] for r in cur_rows]
        elif kind == "rename-columns":
            mapping = op.get("mapping", {})
            if not isinstance(mapping, dict):
                raise ValueError("rename-columns mapping must be an object.")
            cur_headers = [str(mapping.get(h, h)) for h in cur_headers]
        elif kind == "normalize-whitespace":
            cur_rows = [[" ".join(str(c).split()) for c in r] for r in cur_rows]
        elif kind == "deduplicate-rows":
            seen: set[tuple[str, ...]] = set()
            deduped: list[list[str]] = []
            for r in cur_rows:
                t = tuple(r)
                if t not in seen:
                    seen.add(t)
                    deduped.append(r)
            cur_rows = deduped
        elif kind == "sort-rows":
            col = str(op.get("column", ""))
            if col not in cur_headers:
                raise ValueError(f"Unknown sort column '{col}'.")
            idx = cur_headers.index(col)
            reverse = bool(op.get("descending", False))
            cur_rows.sort(key=lambda r: r[idx] if idx < len(r) else "", reverse=reverse)
        elif kind == "filter-rows":
            col = str(op.get("column", ""))
            eq_val = str(op.get("equals", ""))
            if col not in cur_headers:
                raise ValueError(f"Unknown filter column '{col}'.")
            idx = cur_headers.index(col)
            cur_rows = [r for r in cur_rows if (r[idx] if idx < len(r) else "") == eq_val]

    return cur_headers, cur_rows
