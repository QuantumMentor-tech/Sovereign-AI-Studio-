"""
Safe format-specific parser adapters for Step 61.
Never executes active content, evaluates formulas, fetches remote URLs, or runs OCR.
"""
from __future__ import annotations

import csv
import email
import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from typing import Any

from sovereign_backend.knowledge.ingestion.models import ParsedDocument, ParsedTable
from sovereign_backend.knowledge.locators import build_source_locator
from sovereign_backend.knowledge.models import MAX_JSON_DEPTH

PARSER_VERSION = "1.0.0"

_SKIP_HTML_TAGS = frozenset({"script", "style", "noscript", "iframe", "object", "embed", "form"})


class _SafeHtmlExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_depth = 0
        self.blocks: list[dict[str, Any]] = []
        self._buf: list[str] = []
        self._cur_tag = "p"

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in _SKIP_HTML_TAGS:
            self.skip_depth += 1
            return
        if self.skip_depth > 0:
            return
        if t in {"h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "pre"}:
            self._flush()
            self._cur_tag = t

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in _SKIP_HTML_TAGS and self.skip_depth > 0:
            self.skip_depth -= 1
            return
        if self.skip_depth > 0:
            return
        if t in {"h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "pre"}:
            self._flush()

    def handle_data(self, data: str) -> None:
        if self.skip_depth == 0:
            self._buf.append(data)

    def _flush(self) -> None:
        txt = "".join(self._buf).strip()
        self._buf.clear()
        if not txt:
            return
        stype = (
            "heading" if self._cur_tag.startswith("h") else
            "list" if self._cur_tag == "li" else
            "code-block" if self._cur_tag == "pre" else
            "paragraph-group"
        )
        self.blocks.append({
            "section_type": stype,
            "heading": txt[:120] if stype == "heading" else "",
            "text": txt,
            "locator": build_source_locator(section=f"html-{len(self.blocks) + 1}"),
        })

    def finish(self) -> list[dict[str, Any]]:
        self._flush()
        return self.blocks


def _check_json_depth(obj: Any, depth: int = 0) -> None:
    if depth > MAX_JSON_DEPTH:
        raise ValueError(f"JSON nesting depth exceeds maximum ({MAX_JSON_DEPTH}).")
    if isinstance(obj, dict):
        for v in obj.values():
            _check_json_depth(v, depth + 1)
    elif isinstance(obj, list):
        for v in obj:
            _check_json_depth(v, depth + 1)


def parse_source_bytes(*, safe_name: str, fmt: str, raw_bytes: bytes) -> ParsedDocument:
    title = safe_name
    if fmt == "txt":
        text = raw_bytes.decode("utf-8", errors="replace")
        paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        blocks = [
            {
                "section_type": "paragraph-group",
                "heading": "",
                "text": p,
                "locator": build_source_locator(paragraph_index=i),
            }
            for i, p in enumerate(paras)
        ]
        return ParsedDocument(title=title, format=fmt, blocks=blocks)

    if fmt == "md":
        text = raw_bytes.decode("utf-8", errors="replace")
        blocks: list[dict[str, Any]] = []
        cur_heading = ""
        cur_lines: list[str] = []
        for idx, line in enumerate(text.splitlines()):
            if line.lstrip().startswith("#"):
                if cur_lines:
                    blocks.append({
                        "section_type": "paragraph-group",
                        "heading": cur_heading,
                        "text": "\n".join(cur_lines),
                        "locator": build_source_locator(heading_path=cur_heading or "root", line_range=f"1-{idx}"),
                    })
                    cur_lines.clear()
                cur_heading = line.lstrip("#").strip()
                blocks.append({
                    "section_type": "heading",
                    "heading": cur_heading,
                    "text": cur_heading,
                    "locator": build_source_locator(heading_path=cur_heading, line_range=f"{idx + 1}-{idx + 1}"),
                })
            else:
                cur_lines.append(line)
        if cur_lines:
            blocks.append({
                "section_type": "paragraph-group",
                "heading": cur_heading,
                "text": "\n".join(cur_lines),
                "locator": build_source_locator(heading_path=cur_heading or "root"),
            })
        return ParsedDocument(title=title, format=fmt, blocks=blocks)

    if fmt == "html":
        html_text = raw_bytes.decode("utf-8", errors="replace")
        parser = _SafeHtmlExtractor()
        parser.feed(html_text)
        return ParsedDocument(title=title, format=fmt, blocks=parser.finish())

    if fmt in {"csv", "tsv"}:
        delim = "\t" if fmt == "tsv" else ","
        text = raw_bytes.decode("utf-8", errors="replace")
        reader = list(csv.reader(io.StringIO(text), delimiter=delim))
        headers = reader[0] if reader else []
        rows = reader[1:] if len(reader) > 1 else []
        tbl = ParsedTable(
            title=safe_name,
            headers=headers,
            rows=rows,
            locator=build_source_locator(worksheet=safe_name, row_range=f"1-{len(reader)}"),
        )
        summary_block = {
            "section_type": "table-summary",
            "heading": safe_name,
            "text": f"Table {safe_name}: {len(rows)} rows, {len(headers)} columns.",
            "locator": build_source_locator(worksheet=safe_name),
        }
        return ParsedDocument(title=title, format=fmt, worksheet_count=1, blocks=[summary_block], tables=[tbl])

    if fmt in {"json", "jsonl"}:
        text = raw_bytes.decode("utf-8", errors="replace")
        if fmt == "json":
            parsed = json.loads(text)
            _check_json_depth(parsed)
            records = parsed if isinstance(parsed, list) else [parsed]
        else:
            records = []
            for ln in text.splitlines():
                if ln.strip():
                    obj = json.loads(ln)
                    _check_json_depth(obj)
                    records.append(obj)
        blocks = [
            {
                "section_type": "json-record-group",
                "heading": f"Record {i + 1}",
                "text": json.dumps(rec, indent=2, sort_keys=True),
                "locator": build_source_locator(json_pointer=f"/{i}"),
            }
            for i, rec in enumerate(records[:500])
        ]
        return ParsedDocument(title=title, format=fmt, blocks=blocks)

    if fmt == "xml":
        text = raw_bytes.decode("utf-8", errors="replace")
        root = ET.fromstring(text)
        blocks = []
        for idx, elem in enumerate(list(root)[:500]):
            elem_txt = " ".join(t.strip() for t in elem.itertext() if t.strip())
            if elem_txt:
                blocks.append({
                    "section_type": "xml-element-group",
                    "heading": elem.tag,
                    "text": elem_txt,
                    "locator": build_source_locator(xml_path=f"/{root.tag}/{elem.tag}[{idx + 1}]"),
                })
        return ParsedDocument(title=title, format=fmt, blocks=blocks)

    if fmt == "eml":
        msg = email.message_from_bytes(raw_bytes)
        subj = str(msg.get("Subject") or safe_name)
        sender = str(msg.get("From") or "")
        blocks = [{
            "section_type": "email-header",
            "heading": subj,
            "text": f"Subject: {subj}\nFrom: {sender}",
            "locator": build_source_locator(email_part="headers"),
        }]
        if msg.is_multipart():
            for idx, part in enumerate(msg.walk()):
                ctype = part.get_content_type()
                if ctype == "text/plain":
                    payload = part.get_payload(decode=True) or b""
                    blocks.append({
                        "section_type": "email-body",
                        "heading": f"Part {idx}",
                        "text": payload.decode("utf-8", errors="replace"),
                        "locator": build_source_locator(email_part=f"part-{idx}"),
                    })
        else:
            payload = msg.get_payload(decode=True) or b""
            blocks.append({
                "section_type": "email-body",
                "heading": "Body",
                "text": payload.decode("utf-8", errors="replace"),
                "locator": build_source_locator(email_part="body"),
            })
        return ParsedDocument(title=subj, format=fmt, blocks=blocks)

    if fmt == "docx":
        with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
            xml_bytes = zf.read("word/document.xml") if "word/document.xml" in zf.namelist() else b"<document/>"
        root = ET.fromstring(xml_bytes)
        paragraphs = []
        for elem in root.iter():
            if elem.tag.endswith("}p") or elem.tag == "p":
                txt = "".join(t for t in elem.itertext()).strip()
                if txt:
                    paragraphs.append(txt)
        blocks = [
            {
                "section_type": "paragraph-group",
                "heading": "",
                "text": p,
                "locator": build_source_locator(paragraph_index=i),
            }
            for i, p in enumerate(paragraphs)
        ]
        return ParsedDocument(title=title, format=fmt, blocks=blocks)

    if fmt == "xlsx":
        with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
            sheet_names = [n for n in zf.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")]
            rows: list[list[str]] = []
            for sname in sheet_names[:10]:
                sroot = ET.fromstring(zf.read(sname))
                for r_elem in sroot.iter():
                    if r_elem.tag.endswith("}row") or r_elem.tag == "row":
                        row_vals = []
                        for c_elem in r_elem:
                            f_txt = ""
                            v_txt = ""
                            for child in c_elem:
                                if child.tag.endswith("}f") or child.tag == "f":
                                    f_txt = "=" + (child.text or "")
                                elif child.tag.endswith("}v") or child.tag == "v":
                                    v_txt = child.text or ""
                            row_vals.append(f_txt or v_txt)
                        if row_vals:
                            rows.append(row_vals)
        tbl = ParsedTable(
            title=safe_name,
            headers=rows[0] if rows else [],
            rows=rows[1:] if len(rows) > 1 else [],
            locator=build_source_locator(worksheet="sheet1", row_range=f"1-{len(rows)}"),
        )
        return ParsedDocument(title=title, format=fmt, worksheet_count=max(1, len(sheet_names)), tables=[tbl])

    if fmt == "pdf":
        # Safe text-literal extraction from PDF streams (no JS execution, no OCR)
        latin = raw_bytes.decode("latin-1", errors="replace")
        literals = re.findall(r"\(([^()]{1,2000})\)\s*Tj", latin)
        text = "\n".join(literals) if literals else "PDF document (no uncompressed Tj text streams)."
        blocks = [{
            "section_type": "paragraph-group",
            "heading": safe_name,
            "text": text,
            "locator": build_source_locator(page=1),
        }]
        return ParsedDocument(title=title, format=fmt, page_count=1, blocks=blocks)

    raise ValueError(f"No parser adapter for format '{fmt}'.")
