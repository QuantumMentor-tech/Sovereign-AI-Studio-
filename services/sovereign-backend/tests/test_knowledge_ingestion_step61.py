"""
Comprehensive and adversarial tests for Phase 10, Step 61:
Local Document Ingestion and Knowledge Collections.
"""
from __future__ import annotations

import asyncio
import base64
import io
import json
import zipfile
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from sovereign_backend.api.routes.knowledge_collections import knowledge_collections_router
from sovereign_backend.api.routes.knowledge_ingestion import knowledge_ingestion_router
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.knowledge import (
    CollectionOwnershipError,
    KnowledgeService,
    SourceValidationError,
)
from sovereign_backend.knowledge.importer import preview_sovknowledge_archive


@pytest.fixture()
def db_path(tmp_path: Path) -> Path:
    data_dir = tmp_path / "app_data"
    data_dir.mkdir(parents=True, exist_ok=True)
    cfg = DatabaseConfig(data_dir=data_dir)
    asyncio.run(DatabaseManager(cfg).initialize())
    return cfg.db_path


@pytest.fixture()
def know_svc(db_path: Path) -> KnowledgeService:
    return KnowledgeService(db_path)


def test_migration_v33_tables_and_no_vectors(db_path: Path) -> None:
    assert LATEST_VERSION >= 33
    assert len(ALL_MIGRATIONS) >= 33
    with open_connection(db_path) as conn:
        tables = {
            row["name"]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
    expected = {
        "sovereign_knowledge_collections",
        "sovereign_knowledge_collection_settings",
        "sovereign_knowledge_sources",
        "sovereign_knowledge_source_revisions",
        "sovereign_normalized_documents",
        "sovereign_knowledge_sections",
        "sovereign_knowledge_tables",
        "sovereign_knowledge_table_rows",
        "sovereign_ingestion_jobs",
        "sovereign_ingestion_job_events",
        "sovereign_ingestion_validations",
        "sovereign_knowledge_exports",
        "sovereign_knowledge_imports",
        "sovereign_knowledge_policy_versions",
    }
    assert expected.issubset(tables)
    assert not any("rag_answer" in t or "cloud_vector" in t for t in tables)


def test_collection_ownership_and_prohibited_sources(know_svc: KnowledgeService) -> None:
    with pytest.raises(CollectionOwnershipError):
        know_svc.create_collection(name="Missing proj", scope="project")
    with pytest.raises(CollectionOwnershipError):
        know_svc.create_collection(name="Missing ws", scope="workspace", project_id="p1")
    with pytest.raises(CollectionOwnershipError):
        know_svc.create_collection(name="Private leak", scope="private-user", project_id="p1")

    col = know_svc.create_collection(name="Docs", scope="project", project_id="p1")
    for bad_src in ("remote-url", "mailbox", "cloud-drive", "workspace-auto-scan"):
        with pytest.raises(SourceValidationError):
            know_svc.register_source(
                collection_id=col["knowledge_collection_id"],
                source_type=bad_src,
                safe_name="test.txt",
                content_bytes=b"hello",
            )


def test_adversarial_active_content_blocked(know_svc: KnowledgeService) -> None:
    col = know_svc.create_collection(name="Security", scope="private-user")
    cid = col["knowledge_collection_id"]

    # Macro-enabled extension blocked
    with pytest.raises(SourceValidationError):
        know_svc.register_source(
            collection_id=cid,
            source_type="user-selected-local-file",
            safe_name="evil.docm",
            content_bytes=b"dummy",
        )

    # PDF JavaScript / Launch blocked
    with pytest.raises(SourceValidationError):
        know_svc.register_source(
            collection_id=cid,
            source_type="user-selected-local-file",
            safe_name="bad.pdf",
            content_bytes=b"%PDF-1.4\n/JavaScript (app.alert(1))",
        )

    # XML XXE entity bomb blocked
    with pytest.raises(SourceValidationError):
        know_svc.register_source(
            collection_id=cid,
            source_type="user-selected-local-file",
            safe_name="xxe.xml",
            content_bytes=b'<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><root/>',
        )

    # DOCX with vbaProject.bin macro blocked
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("word/document.xml", "<w:document/>")
        zf.writestr("word/vbaProject.bin", b"macro")
    with pytest.raises(SourceValidationError):
        know_svc.register_source(
            collection_id=cid,
            source_type="user-selected-local-file",
            safe_name="macro.docx",
            content_bytes=buf.getvalue(),
        )


def test_formats_revisions_reingestion_cancellation_recovery_export(know_svc: KnowledgeService) -> None:
    col = know_svc.create_collection(name="Engineering", scope="project", project_id="p1")
    cid = col["knowledge_collection_id"]

    # Markdown ingestion
    reg_md = know_svc.register_source(
        collection_id=cid,
        source_type="manual-text",
        safe_name="guide.md",
        content_bytes=b"# Architecture\nLocal-first backend.\n\n## Rules\nNo external calls.",
    )
    src_id = reg_md["source"]["source_id"]
    ing = know_svc.ingest_source(
        src_id,
        content_bytes=b"# Architecture\nLocal-first backend.\n\n## Rules\nNo external calls.",
    )
    assert ing["job"]["state"] == "completed"
    rev1_id = ing["revision"]["source_revision_id"]
    assert len(know_svc.list_sections(rev1_id)) >= 2

    # Unchanged re-ingestion returns changed=False
    re_same = know_svc.reingest_source(
        src_id,
        content_bytes=b"# Architecture\nLocal-first backend.\n\n## Rules\nNo external calls.",
    )
    assert re_same["changed"] is False

    # Changed re-ingestion creates revision 2 & supersedes revision 1
    re_new = know_svc.reingest_source(
        src_id,
        content_bytes=b"# Architecture v2\nUpdated local-first design.",
    )
    assert re_new["changed"] is True
    assert re_new["revision"]["revision_number"] == 2
    assert know_svc.get_revision(rev1_id)["superseded_at"] is not None

    # Cancellation preserves active revision 2
    cancelled = know_svc.ingest_source(
        src_id,
        content_bytes=b"# Cancelled v3",
        simulate_cancel=True,
    )
    assert cancelled["job"]["state"] == "cancelled"
    assert know_svc.get_source(src_id)["active_revision_id"] == re_new["revision"]["source_revision_id"]

    # CSV table extraction & formula non-evaluation
    reg_csv = know_svc.register_source(
        collection_id=cid,
        source_type="approved-productivity-export",
        safe_name="metrics.csv",
        content_bytes=b"item,formula\ncost,=1+1\n",
    )
    ing_csv = know_svc.ingest_source(reg_csv["source"]["source_id"], content_bytes=b"item,formula\ncost,=1+1\n")
    tbls = know_svc.list_tables(ing_csv["revision"]["source_revision_id"])
    assert len(tbls) == 1
    assert tbls[0]["preview_rows"][0][1] == "=1+1"

    # HTML script stripping
    reg_html = know_svc.register_source(
        collection_id=cid,
        source_type="approved-browser-source-export",
        safe_name="page.html",
        content_bytes=b"<html><body><h1>Title</h1><script>alert(1)</script><p>Safe body</p></body></html>",
    )
    ing_html = know_svc.ingest_source(
        reg_html["source"]["source_id"],
        content_bytes=b"<html><body><h1>Title</h1><script>alert(1)</script><p>Safe body</p></body></html>",
    )
    html_text = " ".join(s["normalized_text"] for s in know_svc.list_sections(ing_html["revision"]["source_revision_id"]))
    assert "alert(1)" not in html_text
    assert "Safe body" in html_text

    # Export .sovknowledge archive and verify checksums
    exp = know_svc.export_collection(cid)
    archive_bytes = base64.b64decode(exp["archive_base64"])
    preview = preview_sovknowledge_archive(archive_bytes)
    assert preview["valid"] is True

    # Restart recovery marks non-terminal jobs interrupted
    fake_rev = know_svc.repo.create_revision(
        source_id=src_id,
        knowledge_collection_id=cid,
        source_digest="abc",
        format="md",
        size_bytes=10,
    )
    stuck_job = know_svc.repo.create_job(collection_id=cid, source_id=src_id, revision_id=fake_rev["source_revision_id"])
    assert know_svc.recover_on_startup() >= 1
    assert know_svc.get_job(stuck_job["job_id"])["state"] == "interrupted"

    # Remove source & delete collection
    know_svc.remove_source(src_id)
    assert know_svc.get_source(src_id)["status"] == "removed"
    deleted = know_svc.delete_collection(cid, confirm=True)
    assert deleted["status"] == "deleted"


def test_knowledge_http_routes(db_path: Path) -> None:
    app = FastAPI()
    app.include_router(knowledge_collections_router)
    app.include_router(knowledge_ingestion_router)
    app.state.knowledge_service = KnowledgeService(db_path)
    token = "step61-test-token-at-least-32-chars!!"
    app.state.settings = BackendSettings(auth_token=SecretStr(token))

    with TestClient(app) as client:
        headers = {"Authorization": f"Bearer {token}"}
        assert client.get("/api/v1/knowledge/collections").status_code == 401

        r_col = client.post(
            "/api/v1/knowledge/collections",
            headers=headers,
            json={"name": "API Docs", "scope": "private-user"},
        )
        assert r_col.status_code == 200
        cid = r_col.json()["knowledge_collection_id"]

        r_reg = client.post(
            f"/api/v1/knowledge/collections/{cid}/sources/register",
            headers=headers,
            json={"source_type": "manual-text", "safe_name": "note.txt", "manual_text": "Hello local world."},
        )
        assert r_reg.status_code == 200
        sid = r_reg.json()["source"]["source_id"]

        r_ing = client.post(
            f"/api/v1/knowledge/sources/{sid}/ingest",
            headers=headers,
            json={"manual_text": "Hello local world."},
        )
        assert r_ing.status_code == 200
        assert r_ing.json()["job"]["state"] == "completed"
