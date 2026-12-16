"""
Citation-ready source locator helpers for Step 61 (never exposes absolute paths).
"""
from __future__ import annotations

from typing import Any


def build_source_locator(
    *,
    section: str | None = None,
    heading_path: str | None = None,
    page: int | None = None,
    paragraph_index: int | None = None,
    worksheet: str | None = None,
    cell_range: str | None = None,
    row_range: str | None = None,
    json_pointer: str | None = None,
    xml_path: str | None = None,
    email_part: str | None = None,
    line_range: str | None = None,
) -> dict[str, Any]:
    loc: dict[str, Any] = {}
    if section is not None:
        loc["section"] = section
    if heading_path is not None:
        loc["heading_path"] = heading_path
    if page is not None:
        loc["page"] = page
    if paragraph_index is not None:
        loc["paragraph_index"] = paragraph_index
    if worksheet is not None:
        loc["worksheet"] = worksheet
    if cell_range is not None:
        loc["cell_range"] = cell_range
    if row_range is not None:
        loc["row_range"] = row_range
    if json_pointer is not None:
        loc["json_pointer"] = json_pointer
    if xml_path is not None:
        loc["xml_path"] = xml_path
    if email_part is not None:
        loc["email_part"] = email_part
    if line_range is not None:
        loc["line_range"] = line_range
    return loc
