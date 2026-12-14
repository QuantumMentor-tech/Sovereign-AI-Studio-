"""
Step 56: Document, Spreadsheet, Email, and Structured-Data Tools — unit,
adversarial, security, format-detection, formula-safety, XXE, MIME, and Step 52 integration tests.
"""
from __future__ import annotations

import asyncio
import io
import json
import zipfile

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.productivity_tools import (
    ActiveContentBlockedError,
    ProductivityToolsService,
    assert_safe_xml_bytes,
    detect_format,
    get_format_capability,
    list_format_capabilities,
)
from sovereign_backend.productivity_tools.spreadsheets import apply_structured_tabular_plan
from sovereign_backend.workspace_tools import WorkspaceToolsService


def _make_docx_bytes(*, with_macro: bool = False, with_external_template: bool = False) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(
            "word/document.xml",
            '<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Hello Sovereign DOCX</w:t></w:r></w:p></w:body></w:document>',
        )
        if with_external_template:
            zf.writestr(
                "word/_rels/settings.xml.rels",
                '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/attachedTemplate" Target="https://evil.invalid/t.dotm" TargetMode="External"/></Relationships>',
            )
        if with_macro:
            zf.writestr("word/vbaProject.bin", b"VBA_MACRO_BYTES")
    return buf.getvalue()


def _make_xlsx_bytes() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(
            "xl/workbook.xml",
            '<?xml version="1.0"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Summary" sheetId="1" r:id="rId1"/><sheet name="HiddenData" sheetId="2" state="hidden" r:id="rId2"/></sheets></workbook>',
        )
        zf.writestr(
            "xl/sharedStrings.xml",
            '<?xml version="1.0"?><sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><si><t>Revenue</t></si></sst>',
        )
        zf.writestr(
            "xl/worksheets/sheet1.xml",
            '<?xml version="1.0"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1"><f>SUM(A2:A10)</f><v>42</v></c></row></sheetData></worksheet>',
        )
        zf.writestr(
            "xl/worksheets/sheet2.xml",
            '<?xml version="1.0"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData/></worksheet>',
        )
    return buf.getvalue()


@pytest.fixture
def prod_env(tmp_path):
    data_dir = tmp_path / "app_data"
    data_dir.mkdir()
    cfg = DatabaseConfig(data_dir=data_dir)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())

    ws_dir = tmp_path / "ws"
    ws_dir.mkdir()
    ws_svc = WorkspaceToolsService(cfg.db_path, sovereign_data_dir=data_dir)
    root = ws_svc.roots.register_root(project_id="p1", workspace_id="w1", safe_name="ws", raw_path=str(ws_dir))
    prod_svc = ProductivityToolsService(cfg.db_path, workspace_tools_service=ws_svc)
    return cfg, ws_dir, ws_svc, root, prod_svc


def test_migration_v28_tables_exist(prod_env):
    cfg, *_ = prod_env
    assert LATEST_VERSION >= 28
    with open_connection(cfg.db_path) as conn:
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        names = {r["name"] for r in rows}
    expected = {
        "sovereign_format_capabilities",
        "sovereign_format_adapter_versions",
        "sovereign_document_records",
        "sovereign_spreadsheet_records",
        "sovereign_email_message_records",
        "sovereign_email_drafts",
        "sovereign_data_profiles",
        "sovereign_data_validation_runs",
        "sovereign_productivity_transformations",
        "sovereign_productivity_export_proposals",
        "sovereign_productivity_tool_policy_versions",
    }
    assert expected.issubset(names)


def test_format_registry_and_detection_mismatch():
    formats = {f["format_id"]: f for f in [x.to_sanitized_dict() for x in list_format_capabilities()]}
    assert formats["md"]["capability_state"] == "available"
    assert formats["pdf"]["capability_state"] == "metadata-only"
    assert formats["msg"]["capability_state"] == "unavailable"
    assert get_format_capability("eml").capability_state == "available"

    # Executable renamed to .docx must be rejected
    det = detect_format(filename="evil.docx", data=b"MZ\x90\x00\x03\x00")
    assert det.format_match is False
    assert det.capability_state == "invalid"
    assert "executable_magic_bytes_blocked" in det.safe_warning_codes


def test_document_docx_html_and_pdf_security(prod_env):
    _, ws_dir, _, root, prod_svc = prod_env

    # Safe DOCX
    (ws_dir / "safe.docx").write_bytes(_make_docx_bytes())
    res = prod_svc.inspect_workspace_file(workspace_root_id=root.workspace_root_id, relative_path="safe.docx")
    assert res["category"] == "document"
    assert "Hello Sovereign DOCX" in res["record"]["preview"]["text_excerpt"]

    # Macro-enabled DOCX blocked
    (ws_dir / "macro.docx").write_bytes(_make_docx_bytes(with_macro=True))
    with pytest.raises(ActiveContentBlockedError):
        prod_svc.inspect_workspace_file(workspace_root_id=root.workspace_root_id, relative_path="macro.docx")

    # External template DOCX blocked
    (ws_dir / "ext.docx").write_bytes(_make_docx_bytes(with_external_template=True))
    with pytest.raises(ActiveContentBlockedError):
        prod_svc.inspect_workspace_file(workspace_root_id=root.workspace_root_id, relative_path="ext.docx")

    # PDF metadata-only + JS/Launch detection
    (ws_dir / "doc.pdf").write_bytes(b"%PDF-1.7\n1 0 obj << /JavaScript (app.alert(1)) /Launch (cmd.exe) >> endobj")
    pdf_res = prod_svc.inspect_workspace_file(workspace_root_id=root.workspace_root_id, relative_path="doc.pdf")
    assert "pdf_javascript_blocked" in pdf_res["record"]["warnings"]
    assert "pdf_launch_or_open_action_blocked" in pdf_res["record"]["warnings"]


def test_spreadsheet_xlsx_csv_injection_and_structured_transform(prod_env):
    _, ws_dir, _, root, prod_svc = prod_env

    # XLSX preserves formula as text, never evaluates, detects hidden sheet
    (ws_dir / "sheet.xlsx").write_bytes(_make_xlsx_bytes())
    wb_res = prod_svc.inspect_workspace_file(workspace_root_id=root.workspace_root_id, relative_path="sheet.xlsx")
    wb = wb_res["record"]
    assert wb["calculation_state"] == "never-evaluated"
    assert wb["formula_count"] == 1
    assert "hidden_worksheet_detected" in wb["warnings"]
    assert wb["worksheets"][0]["preview_rows"][0][1] == "=SUM(A2:A10)"

    # CSV formula injection neutralization + Step 52 handoff
    tr = prod_svc.propose_safe_csv_export(
        workspace_root_id=root.workspace_root_id,
        target_relative_path="out.csv",
        rows=[["Name", "Formula"], ["Alice", "=CMD|' /C calc'!A0"]],
    )
    assert "csv_formula_cells_neutralized" in tr["warnings"]
    assert "'=CMD" in tr["safe_preview"]["text_excerpt"]

    approved = prod_svc.approve_transformation(
        transformation_id=tr["transformation_id"],
        expected_revision=tr["revision"],
    )
    assert approved["state"] == "approved"
    assert approved["workspace_proposal_id"] is not None

    # Structured tabular plan blocks arbitrary ops
    hdrs, out_rows = apply_structured_tabular_plan(
        headers=["a", "b"],
        rows=[[" 1 ", "x"], [" 1 ", "x"], ["2", "y"]],
        operations=[{"op": "normalize-whitespace"}, {"op": "deduplicate-rows"}],
    )
    assert hdrs == ["a", "b"]
    assert out_rows == [["1", "x"], ["2", "y"]]
    with pytest.raises(ValueError):
        apply_structured_tabular_plan(headers=["a"], rows=[["1"]], operations=[{"op": "eval_python"}])


def test_email_eml_sanitization_attachments_and_local_drafts(prod_env):
    _, ws_dir, _, root, prod_svc = prod_env

    eml_bytes = (
        b"From: Alice <alice@example.com>\r\n"
        b"To: Bob <bob@example.com>\r\n"
        b"Subject: Quarterly Review\r\n"
        b"Message-ID: <msg-1@example.com>\r\n"
        b"MIME-Version: 1.0\r\n"
        b"Content-Type: multipart/mixed; boundary=\"BOUND\"\r\n\r\n"
        b"--BOUND\r\n"
        b"Content-Type: text/html; charset=\"utf-8\"\r\n\r\n"
        b"<html><script>steal()</script><img width=\"1\" height=\"1\" src=\"https://track.invalid/p.gif\"><p>Hello Bob</p></html>\r\n"
        b"--BOUND\r\n"
        b"Content-Type: application/octet-stream\r\n"
        b"Content-Disposition: attachment; filename=\"invoice.pdf.exe\"\r\n\r\n"
        b"MZFAKE\r\n"
        b"--BOUND--\r\n"
    )
    (ws_dir / "msg.eml").write_bytes(eml_bytes)
    res = prod_svc.inspect_workspace_file(workspace_root_id=root.workspace_root_id, relative_path="msg.eml")
    msg = res["record"]
    assert "steal()" not in msg["sanitized_preview_text"]
    assert "Hello Bob" in msg["sanitized_preview_text"]
    assert "tracking_pixel_blocked" in msg["security_warnings"]
    assert "dangerous_attachment_blocked" in msg["security_warnings"]
    assert msg["attachments"][0]["risk_state"] == "blocked-dangerous"

    draft = prod_svc.create_email_draft(
        to=["bob@example.com"],
        bcc=["secret@example.com"],
        subject="Re: Quarterly Review",
        plain_text_body="Draft reply text",
        in_reply_to="<msg-1@example.com>",
    )
    assert draft["status"] == "draft"
    assert "bcc_recipients_present" in draft["security_warnings"]
    with pytest.raises(ValueError):
        prod_svc.update_email_draft(
            draft_id=draft["draft_id"],
            expected_revision=999,
            to=["bob@example.com"],
            cc=[],
            bcc=[],
            subject="Updated",
            plain_text_body="Body",
        )


def test_structured_data_json_xml_xxe_and_validation(prod_env):
    _, ws_dir, _, root, prod_svc = prod_env

    # XML XXE blocked
    with pytest.raises(ActiveContentBlockedError):
        assert_safe_xml_bytes(b'<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><r>&xxe;</r>')

    # JSON profiling + declarative validation
    (ws_dir / "users.json").write_text(
        json.dumps([{"id": 1, "role": "admin"}, {"id": 1, "role": "guest"}, {"id": 2, "role": ""}]),
        encoding="utf-8",
    )
    res = prod_svc.inspect_workspace_file(workspace_root_id=root.workspace_root_id, relative_path="users.json")
    assert res["category"] == "data"
    assert res["record"]["record_count"] == 3

    val = prod_svc.validate_data_records(
        records=[{"id": 1, "role": "admin"}, {"id": 1, "role": "guest"}, {"id": 2, "role": ""}],
        rules=[
            {"rule_id": "r1", "field": "id", "rule": "unique"},
            {"rule_id": "r2", "field": "role", "rule": "required"},
        ],
    )
    assert val["passed"] is False
    assert val["results"][0]["failure_count"] == 1
    assert val["results"][1]["failure_count"] == 1
