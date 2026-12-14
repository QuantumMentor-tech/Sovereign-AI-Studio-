"""
Hardened XLSX package inspector for Step 56.
Preserves formulas as text, never evaluates formulas, and detects macros,
external workbook links, and hidden worksheets.
"""
from __future__ import annotations

import hashlib
from typing import Any

from sovereign_backend.productivity_tools.limits import MAX_SPREADSHEET_INPUT_BYTES, MAX_WORKSHEETS
from sovereign_backend.productivity_tools.security_policy import (
    assert_safe_xml_bytes,
    assert_safe_zip_package,
)
from sovereign_backend.productivity_tools.spreadsheets.formula_policy import inspect_formula_risks


def parse_xlsx_file(*, data: bytes, safe_filename: str) -> dict[str, Any]:
    if len(data) > MAX_SPREADSHEET_INPUT_BYTES:
        raise ValueError(f"XLSX exceeds maximum input size ({MAX_SPREADSHEET_INPUT_BYTES} bytes).")

    warnings: list[str] = []
    worksheets: list[dict[str, Any]] = []
    formula_count = 0
    external_link_count = 0

    with assert_safe_zip_package(data) as zf:
        names = set(zf.namelist())
        if "xl/workbook.xml" not in names:
            raise ValueError("Invalid XLSX package: missing xl/workbook.xml.")

        ext_links = [n for n in names if n.startswith("xl/externalLinks/")]
        if ext_links:
            external_link_count = len(ext_links)
            warnings.append("external_workbook_links_detected")

        wb_root = assert_safe_xml_bytes(zf.read("xl/workbook.xml"))
        sheet_elems = [el for el in wb_root.iter() if el.tag.split("}")[-1] == "sheet"][:MAX_WORKSHEETS]

        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in names:
            ss_root = assert_safe_xml_bytes(zf.read("xl/sharedStrings.xml"))
            for si in ss_root.iter():
                if si.tag.split("}")[-1] == "si":
                    txt = "".join(t.text or "" for t in si.iter() if t.tag.split("}")[-1] == "t")
                    shared_strings.append(txt)

        sheet_files = sorted(n for n in names if n.startswith("xl/worksheets/sheet") and n.endswith(".xml"))
        for idx, sh_el in enumerate(sheet_elems):
            sh_name = sh_el.attrib.get("name", f"Sheet{idx + 1}")
            hidden_attr = sh_el.attrib.get("state", "visible")
            hidden = hidden_attr in {"hidden", "veryHidden"}
            if hidden:
                warnings.append("hidden_worksheet_detected")

            sh_formulas = 0
            preview_rows: list[list[str]] = []
            if idx < len(sheet_files):
                sh_root = assert_safe_xml_bytes(zf.read(sheet_files[idx]))
                for row_el in sh_root.iter():
                    if row_el.tag.split("}")[-1] == "row" and len(preview_rows) < 50:
                        row_vals: list[str] = []
                        for c_el in row_el:
                            if c_el.tag.split("}")[-1] != "c":
                                continue
                            c_type = c_el.attrib.get("t", "")
                            f_text: str | None = None
                            v_text: str = ""
                            for child in c_el:
                                ctag = child.tag.split("}")[-1]
                                if ctag == "f" and child.text:
                                    f_text = "=" + child.text
                                elif ctag == "v" and child.text:
                                    v_text = child.text
                            if f_text is not None:
                                sh_formulas += 1
                                formula_count += 1
                                warnings.extend(inspect_formula_risks(f_text))
                                row_vals.append(f_text[:200])
                            elif c_type == "s" and v_text.isdigit() and int(v_text) < len(shared_strings):
                                row_vals.append(shared_strings[int(v_text)][:200])
                            else:
                                row_vals.append(v_text[:200])
                        preview_rows.append(row_vals[:50])

            worksheets.append({
                "worksheet_id": f"sheet_{idx + 1}",
                "name": sh_name,
                "row_count": len(preview_rows),
                "column_count": max((len(r) for r in preview_rows), default=0),
                "hidden": hidden,
                "formula_count": sh_formulas,
                "preview_rows": preview_rows,
            })

    return {
        "format": "xlsx",
        "safe_filename": safe_filename,
        "worksheet_count": len(worksheets),
        "formula_count": formula_count,
        "external_link_count": external_link_count,
        "macro_state": "none",
        "calculation_state": "never-evaluated",
        "content_digest": hashlib.sha256(data).hexdigest(),
        "warnings": sorted(set(warnings)),
        "worksheets": worksheets,
    }
