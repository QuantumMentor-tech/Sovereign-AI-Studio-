"""
Comprehensive and adversarial tests for Phase 10, Step 62:
Embedding, Vector, Keyword, and Hybrid Search.
"""
from __future__ import annotations

import asyncio
import math
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from sovereign_backend.api.routes.retrieval import retrieval_router
from sovereign_backend.api.routes.retrieval_indexing import retrieval_indexing_router
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.knowledge import KnowledgeService
from sovereign_backend.retrieval import RetrievalPolicyError, RetrievalService, VectorValidationError
from sovereign_backend.retrieval.embeddings.vector_validation import (
    deserialize_float32_vector,
    serialize_float32_vector,
    validate_and_normalize_vector,
)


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


@pytest.fixture()
def ret_svc(db_path: Path) -> RetrievalService:
    return RetrievalService(db_path)


def test_migration_v34_tables_and_fts5(db_path: Path) -> None:
    assert LATEST_VERSION >= 34
    assert len(ALL_MIGRATIONS) >= 34
    with open_connection(db_path) as conn:
        tables = {
            row["name"]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
    expected = {
        "sovereign_chunking_profiles",
        "sovereign_retrieval_chunks",
        "sovereign_retrieval_chunks_fts",
        "sovereign_embedding_models",
        "sovereign_embedding_profiles",
        "sovereign_embedding_vectors",
        "sovereign_retrieval_index_generations",
        "sovereign_retrieval_index_states",
        "sovereign_retrieval_index_jobs",
        "sovereign_search_benchmarks",
    }
    assert expected.issubset(tables)


def test_vector_validation_and_serialization() -> None:
    with pytest.raises(VectorValidationError, match="NaN"):
        validate_and_normalize_vector([1.0, float("nan")], expected_dim=2)
    with pytest.raises(VectorValidationError, match="Infinity"):
        validate_and_normalize_vector([1.0, float("inf")], expected_dim=2)
    with pytest.raises(VectorValidationError, match="Zero-norm"):
        validate_and_normalize_vector([0.0, 0.0], expected_dim=2)
    with pytest.raises(VectorValidationError, match="dimension"):
        validate_and_normalize_vector([1.0], expected_dim=2)

    normed = validate_and_normalize_vector([3.0, 4.0], expected_dim=2, normalize=True)
    assert math.isclose(normed[0], 0.6, rel_tol=1e-6)
    assert math.isclose(normed[1], 0.8, rel_tol=1e-6)

    blob, csum = serialize_float32_vector(normed)
    restored = deserialize_float32_vector(blob, expected_dim=2, expected_checksum=csum)
    assert math.isclose(restored[0], 0.6, rel_tol=1e-6)

    with pytest.raises(VectorValidationError, match="checksum"):
        deserialize_float32_vector(blob, expected_dim=2, expected_checksum="deadbeef")


def test_indexing_keyword_vector_hybrid_isolation_and_benchmarks(
    know_svc: KnowledgeService,
    ret_svc: RetrievalService,
) -> None:
    # Setup two project-isolated collections
    c1 = know_svc.create_collection(name="Proj1 Docs", scope="project", project_id="p1")
    c2 = know_svc.create_collection(name="Proj2 Docs", scope="project", project_id="p2")
    cid1 = c1["knowledge_collection_id"]
    cid2 = c2["knowledge_collection_id"]

    r1 = know_svc.register_source(
        collection_id=cid1,
        source_type="manual-text",
        safe_name="arch.md",
        content_bytes=b"# Local Retrieval\nSQLite FTS5 keyword search and float32 vector cosine similarity.",
    )
    know_svc.ingest_source(
        r1["source"]["source_id"],
        content_bytes=b"# Local Retrieval\nSQLite FTS5 keyword search and float32 vector cosine similarity.",
    )
    r2 = know_svc.register_source(
        collection_id=cid1,
        source_type="approved-productivity-export",
        safe_name="metrics.csv",
        content_bytes=b"metric,value\nlatency_ms,=10+2\n",
    )
    know_svc.ingest_source(r2["source"]["source_id"], content_bytes=b"metric,value\nlatency_ms,=10+2\n")

    # Register & validate deterministic test embedding model + profile
    model = ret_svc.register_embedding_model(
        embedding_model_id="test-det-64",
        display_name="Test Deterministic 64d",
        adapter_id="test-deterministic-embedding",
        model_revision="1.0.0",
        vector_dimension=64,
        maximum_input_tokens=512,
        tokenizer_id="whitespace",
        user_approved=True,
    )
    val = ret_svc.validate_embedding_model(model["embedding_model_id"])
    assert val["validation"]["valid"] is True

    prof = ret_svc.create_embedding_profile(
        embedding_model_id=model["embedding_model_id"],
        pooling_strategy="mean-pooling",
        vector_dtype="float32",
        normalize_vectors=True,
        batch_size=8,
    )

    # Index collection 1
    idx_res = ret_svc.index_collection(
        cid1,
        chunking_profile_id="default-500",
        embedding_profile_id=prof["embedding_profile_id"],
    )
    assert idx_res["job"]["state"] == "completed"
    assert idx_res["index_state"]["hybrid_state"] == "ready"
    gen1_id = idx_res["index_state"]["active_generation_id"]

    # Keyword search
    kw = ret_svc.search(query="SQLite FTS5", collection_ids=[cid1], retrieval_mode="keyword", project_id="p1")
    assert kw["retrieval_mode"] == "keyword"
    assert kw["total"] >= 1
    assert kw["results"][0]["source_title"] == "arch.md"

    # Vector search
    vec = ret_svc.search(query="cosine similarity", collection_ids=[cid1], retrieval_mode="vector", project_id="p1")
    assert vec["retrieval_mode"] == "vector"
    assert vec["total"] >= 1

    # Hybrid RRF search
    hyb = ret_svc.search(query="SQLite cosine similarity", collection_ids=[cid1], retrieval_mode="hybrid", project_id="p1")
    assert hyb["retrieval_mode"] == "hybrid"
    assert hyb["total"] >= 1
    assert hyb["results"][0]["explanation"]["retrieval_mode"] == "hybrid"

    # Cross-project search blocked
    with pytest.raises(RetrievalPolicyError):
        ret_svc.search(query="SQLite", collection_ids=[cid2], retrieval_mode="keyword", project_id="p1")

    # Cancellation preserves previous active generation
    cancel_res = ret_svc.index_collection(
        cid1,
        chunking_profile_id="default-500",
        embedding_profile_id=prof["embedding_profile_id"],
        rebuild=True,
        simulate_cancel=True,
    )
    assert cancel_res["job"]["state"] == "cancelled"
    assert cancel_res["index_state"]["active_generation_id"] == gen1_id

    # Labeled benchmark
    bench = ret_svc.run_benchmark(
        collection_id=cid1,
        retrieval_mode="hybrid",
        queries=[{"query_text": "SQLite FTS5", "relevant_source_ids": [r1["source"]["source_id"]]}],
    )
    assert bench["precision_at_k"] is not None
    assert bench["mrr"] == 1.0

    # Stale index detection after source re-ingestion
    know_svc.reingest_source(
        r1["source"]["source_id"],
        content_bytes=b"# Local Retrieval v2\nUpdated content.",
    )
    st_after = ret_svc.get_collection_index_state(cid1)
    assert st_after["stale"] is True


def test_retrieval_http_routes_and_adversarial_bounds(
    db_path: Path,
    know_svc: KnowledgeService,
    ret_svc: RetrievalService,
) -> None:
    app = FastAPI()
    app.include_router(retrieval_router)
    app.include_router(retrieval_indexing_router)
    app.state.retrieval_service = ret_svc
    token = "step62-test-token-at-least-32-chars!!"
    app.state.settings = BackendSettings(auth_token=SecretStr(token))

    col = know_svc.create_collection(name="API Col", scope="private-user")
    cid = col["knowledge_collection_id"]
    reg = know_svc.register_source(collection_id=cid, source_type="manual-text", safe_name="doc.txt", content_bytes=b"Sovereign local retrieval test.")
    know_svc.ingest_source(reg["source"]["source_id"], content_bytes=b"Sovereign local retrieval test.")

    with TestClient(app) as client:
        headers = {"Authorization": f"Bearer {token}"}
        assert client.get("/api/v1/retrieval/chunking-profiles").status_code == 401

        r_idx = client.post(
            f"/api/v1/retrieval/collections/{cid}/index",
            headers=headers,
            json={"chunking_profile_id": "default-500"},
        )
        assert r_idx.status_code == 200
        assert r_idx.json()["index_state"]["keyword_state"] == "ready"

        # Hybrid falls back honestly to keyword when no vector index is built
        r_search = client.post(
            "/api/v1/retrieval/search",
            headers=headers,
            json={"query": "Sovereign", "collection_ids": [cid], "retrieval_mode": "hybrid"},
        )
        assert r_search.status_code == 200
        assert r_search.json()["retrieval_mode"] == "keyword"
        assert r_search.json()["total"] == 1

        # Raw SQL / unsupported metadata filter rejected
        r_bad_filter = client.post(
            "/api/v1/retrieval/search",
            headers=headers,
            json={
                "query": "Sovereign",
                "collection_ids": [cid],
                "retrieval_mode": "keyword",
                "metadata_filters": {"1=1; DROP TABLE": ["x"]},
            },
        )
        assert r_bad_filter.status_code == 400
