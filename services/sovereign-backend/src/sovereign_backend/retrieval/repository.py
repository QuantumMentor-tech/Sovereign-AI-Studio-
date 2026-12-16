"""
SQLite repository for Step 62: Embedding, Vector, Keyword, and Hybrid Search.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.database.connection import open_connection
from sovereign_backend.retrieval.chunking_profiles import BUILTIN_CHUNKING_PROFILES
from sovereign_backend.retrieval.models import DEFAULT_RRF_K, HYBRID_FUSION_VERSION, RETRIEVAL_POLICY_VERSION, utc_now_iso
from sovereign_backend.retrieval.search.keyword import build_safe_fts_query, probe_fts5_available


class RetrievalRepository:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with open_connection(self.db_path) as conn:
            yield conn
            conn.commit()

    def ensure_defaults(self) -> None:
        now = utc_now_iso()
        with self._connect() as conn:
            if not conn.execute("SELECT 1 FROM sovereign_retrieval_policy_versions WHERE version = ?", (RETRIEVAL_POLICY_VERSION,)).fetchone():
                conn.execute(
                    "INSERT INTO sovereign_retrieval_policy_versions (policy_version_id, version, created_at) VALUES (?, ?, ?)",
                    (str(uuid.uuid4()), RETRIEVAL_POLICY_VERSION, now),
                )
            for pid, prof in BUILTIN_CHUNKING_PROFILES.items():
                if not conn.execute("SELECT 1 FROM sovereign_chunking_profiles WHERE chunking_profile_id = ?", (pid,)).fetchone():
                    conn.execute(
                        """
                        INSERT INTO sovereign_chunking_profiles (
                            chunking_profile_id, display_name, profile_version, target_tokens,
                            maximum_tokens, minimum_tokens, overlap_tokens, preserve_headings,
                            preserve_code_blocks, preserve_tables, preserve_lists,
                            format_rules_json, status, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, 1, 1, 1, '{}', 'active', ?)
                        """,
                        (
                            pid, prof["display_name"], prof["profile_version"], prof["target_tokens"],
                            prof["maximum_tokens"], prof["minimum_tokens"], prof["overlap_tokens"], now,
                        ),
                    )
            if not conn.execute("SELECT 1 FROM sovereign_hybrid_search_profiles WHERE hybrid_profile_id = 'rrf-default'").fetchone():
                conn.execute(
                    """
                    INSERT INTO sovereign_hybrid_search_profiles (
                        hybrid_profile_id, fusion_algorithm, fusion_version,
                        keyword_weight, vector_weight, fusion_constant, created_at
                    ) VALUES ('rrf-default', 'reciprocal-rank-fusion', ?, 1.0, 1.0, ?, ?)
                    """,
                    (HYBRID_FUSION_VERSION, DEFAULT_RRF_K, now),
                )

    def list_chunking_profiles(self) -> list[dict[str, Any]]:
        self.ensure_defaults()
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM sovereign_chunking_profiles WHERE status = 'active' ORDER BY target_tokens DESC").fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["format_rules"] = json.loads(d.pop("format_rules_json", "{}") or "{}")
                out.append(d)
            return out

    def get_chunking_profile(self, profile_id: str) -> dict[str, Any] | None:
        self.ensure_defaults()
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM sovereign_chunking_profiles WHERE chunking_profile_id = ?", (profile_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["format_rules"] = json.loads(d.pop("format_rules_json", "{}") or "{}")
            return d

    def list_hybrid_profiles(self) -> list[dict[str, Any]]:
        self.ensure_defaults()
        with self._connect() as conn:
            return [dict(r) for r in conn.execute("SELECT * FROM sovereign_hybrid_search_profiles").fetchall()]

    # ── Embedding Models & Profiles ──────────────────────────────────────────

    def register_embedding_model(self, **kwargs: Any) -> dict[str, Any]:
        mid = kwargs.get("embedding_model_id") or f"emod_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO sovereign_embedding_models (
                    embedding_model_id, display_name, adapter_id, model_revision,
                    vector_dimension, maximum_input_tokens, tokenizer_id,
                    supported_pooling_json, normalization_policy, is_test_adapter,
                    validated, user_approved, status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    mid, kwargs["display_name"], kwargs["adapter_id"], kwargs["model_revision"],
                    kwargs["vector_dimension"], kwargs["maximum_input_tokens"], kwargs["tokenizer_id"],
                    json.dumps(kwargs.get("supported_pooling") or ["mean-pooling"]),
                    kwargs.get("normalization_policy", "l2"),
                    1 if kwargs.get("is_test_adapter") else 0,
                    1 if kwargs.get("validated") else 0,
                    1 if kwargs.get("user_approved", True) else 0,
                    kwargs.get("status", "registered"), now, now,
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_embedding_model_revisions (
                    model_revision_id, embedding_model_id, model_revision,
                    vector_dimension, maximum_input_tokens, validated_at, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (f"emrev_{uuid.uuid4().hex[:12]}", mid, kwargs["model_revision"], kwargs["vector_dimension"], kwargs["maximum_input_tokens"], now if kwargs.get("validated") else None, now),
            )
        return self.get_embedding_model(mid)  # type: ignore[return-value]

    def get_embedding_model(self, model_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM sovereign_embedding_models WHERE embedding_model_id = ?", (model_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["supported_pooling"] = json.loads(d.pop("supported_pooling_json", "[]") or "[]")
            d["is_test_adapter"] = bool(d["is_test_adapter"])
            d["validated"] = bool(d["validated"])
            d["user_approved"] = bool(d["user_approved"])
            return d

    def list_embedding_models(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM sovereign_embedding_models ORDER BY created_at DESC").fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["supported_pooling"] = json.loads(d.pop("supported_pooling_json", "[]") or "[]")
                d["is_test_adapter"] = bool(d["is_test_adapter"])
                d["validated"] = bool(d["validated"])
                d["user_approved"] = bool(d["user_approved"])
                out.append(d)
            return out

    def mark_embedding_model_validated(self, model_id: str, valid: bool) -> dict[str, Any]:
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                "UPDATE sovereign_embedding_models SET validated = ?, status = ?, updated_at = ? WHERE embedding_model_id = ?",
                (1 if valid else 0, "ready" if valid else "invalid", now, model_id),
            )
        res = self.get_embedding_model(model_id)
        if res is None:
            raise KeyError(f"Embedding model '{model_id}' not found.")
        return res

    def create_embedding_profile(self, **kwargs: Any) -> dict[str, Any]:
        pid = kwargs.get("embedding_profile_id") or f"eprof_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_embedding_profiles (
                    embedding_profile_id, embedding_model_id, model_revision, adapter_id,
                    adapter_version, tokenizer_id, pooling_strategy, maximum_input_tokens,
                    vector_dimension, vector_dtype, normalize_vectors, batch_size, device_mode,
                    hardware_requirements_json, status, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', 1, ?, ?)
                """,
                (
                    pid, kwargs["embedding_model_id"], kwargs["model_revision"], kwargs["adapter_id"],
                    kwargs.get("adapter_version", "1.0.0"), kwargs["tokenizer_id"],
                    kwargs.get("pooling_strategy", "mean-pooling"), kwargs["maximum_input_tokens"],
                    kwargs["vector_dimension"], kwargs.get("vector_dtype", "float32"),
                    1 if kwargs.get("normalize_vectors", True) else 0,
                    kwargs.get("batch_size", 16), kwargs.get("device_mode", "cpu"),
                    json.dumps(kwargs.get("hardware_requirements") or {}), now, now,
                ),
            )
        return self.get_embedding_profile(pid)  # type: ignore[return-value]

    def get_embedding_profile(self, profile_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM sovereign_embedding_profiles WHERE embedding_profile_id = ?", (profile_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["hardware_requirements"] = json.loads(d.pop("hardware_requirements_json", "{}") or "{}")
            d["normalize_vectors"] = bool(d["normalize_vectors"])
            return d

    def list_embedding_profiles(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM sovereign_embedding_profiles ORDER BY updated_at DESC").fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["hardware_requirements"] = json.loads(d.pop("hardware_requirements_json", "{}") or "{}")
                d["normalize_vectors"] = bool(d["normalize_vectors"])
                out.append(d)
            return out

    def update_embedding_profile(self, profile_id: str, **fields: Any) -> dict[str, Any]:
        cur = self.get_embedding_profile(profile_id)
        if cur is None:
            raise KeyError(f"Embedding profile '{profile_id}' not found.")
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_embedding_profiles
                SET batch_size = ?, status = ?, pooling_strategy = ?, revision = ?, updated_at = ?
                WHERE embedding_profile_id = ?
                """,
                (
                    fields.get("batch_size", cur["batch_size"]),
                    fields.get("status", cur["status"]),
                    fields.get("pooling_strategy", cur["pooling_strategy"]),
                    int(cur["revision"]) + 1,
                    now,
                    profile_id,
                ),
            )
        return self.get_embedding_profile(profile_id)  # type: ignore[return-value]

    # ── Index State, Generations, Jobs ───────────────────────────────────────

    def get_index_state(self, collection_id: str) -> dict[str, Any]:
        now = utc_now_iso()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_retrieval_index_states WHERE knowledge_collection_id = ?",
                (collection_id,),
            ).fetchone()
            if row is None:
                conn.execute(
                    """
                    INSERT INTO sovereign_retrieval_index_states (
                        knowledge_collection_id, chunks_state, keyword_state,
                        vectors_state, hybrid_state, updated_at
                    ) VALUES (?, 'not-indexed', 'not-indexed', 'not-indexed', 'not-indexed', ?)
                    """,
                    (collection_id, now),
                )
                conn.commit()
                row = conn.execute(
                    "SELECT * FROM sovereign_retrieval_index_states WHERE knowledge_collection_id = ?",
                    (collection_id,),
                ).fetchone()
            d = dict(row)
            d["stale"] = bool(d["stale"])
            return d

    def create_generation_and_job(
        self,
        *,
        collection_id: str,
        chunking_profile_id: str,
        embedding_profile_id: str | None,
        job_type: str = "index",
    ) -> tuple[str, dict[str, Any]]:
        gen_id = f"igen_{uuid.uuid4().hex[:14]}"
        job_id = f"ijob_{uuid.uuid4().hex[:14]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_retrieval_index_generations (
                    generation_id, knowledge_collection_id, chunking_profile_id,
                    embedding_profile_id, status, created_at
                ) VALUES (?, ?, ?, ?, 'building', ?)
                """,
                (gen_id, collection_id, chunking_profile_id, embedding_profile_id, now),
            )
            conn.execute(
                """
                INSERT INTO sovereign_retrieval_index_jobs (
                    job_id, knowledge_collection_id, generation_id, job_type,
                    state, current_stage, created_at, updated_at
                ) VALUES (?, ?, ?, ?, 'created', 'created', ?, ?)
                """,
                (job_id, collection_id, gen_id, job_type, now, now),
            )
            conn.execute(
                "INSERT INTO sovereign_retrieval_index_job_events (event_id, job_id, state, stage, message, created_at) VALUES (?, ?, 'created', 'created', 'Index job created', ?)",
                (f"ievt_{uuid.uuid4().hex[:12]}", job_id, now),
            )
        return gen_id, self.get_index_job(job_id)  # type: ignore[return-value]

    def get_index_job(self, job_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM sovereign_retrieval_index_jobs WHERE job_id = ?", (job_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["cancel_requested"] = bool(d["cancel_requested"])
            return d

    def list_index_jobs(self, *, collection_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if collection_id:
                rows = conn.execute("SELECT * FROM sovereign_retrieval_index_jobs WHERE knowledge_collection_id = ? ORDER BY created_at DESC", (collection_id,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM sovereign_retrieval_index_jobs ORDER BY created_at DESC").fetchall()
            return [{**dict(r), "cancel_requested": bool(r["cancel_requested"])} for r in rows]

    def update_index_job(self, job_id: str, **fields: Any) -> dict[str, Any]:
        cur = self.get_index_job(job_id)
        if cur is None:
            raise KeyError(f"Index job '{job_id}' not found.")
        now = utc_now_iso()
        new_state = fields.get("state", cur["state"])
        new_stage = fields.get("current_stage", new_state)
        completed = now if new_state in {"completed", "cancelled", "failed", "interrupted"} else cur["completed_at"]
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_retrieval_index_jobs
                SET state = ?, current_stage = ?, chunks_created = ?, vectors_created = ?,
                    error_message = ?, cancel_requested = ?, updated_at = ?, completed_at = ?
                WHERE job_id = ?
                """,
                (
                    new_state, new_stage,
                    fields.get("chunks_created", cur["chunks_created"]),
                    fields.get("vectors_created", cur["vectors_created"]),
                    fields.get("error_message", cur["error_message"]),
                    1 if fields.get("cancel_requested", cur["cancel_requested"]) else 0,
                    now, completed, job_id,
                ),
            )
            conn.execute(
                "INSERT INTO sovereign_retrieval_index_job_events (event_id, job_id, state, stage, message, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (f"ievt_{uuid.uuid4().hex[:12]}", job_id, new_state, new_stage, fields.get("event_message", ""), now),
            )
        return self.get_index_job(job_id)  # type: ignore[return-value]

    def activate_generation(
        self,
        *,
        collection_id: str,
        generation_id: str,
        chunking_profile_id: str,
        embedding_profile: dict[str, Any] | None,
        chunks: list[dict[str, Any]],
        source_titles: dict[str, str],
        vectors: list[dict[str, Any]],
    ) -> dict[str, Any]:
        now = utc_now_iso()
        with self._connect() as conn:
            # Deactivate previous active chunks & vectors for this collection
            conn.execute("UPDATE sovereign_retrieval_chunks SET active = 0 WHERE knowledge_collection_id = ?", (collection_id,))
            conn.execute("UPDATE sovereign_embedding_vectors SET active = 0 WHERE knowledge_collection_id = ?", (collection_id,))
            if probe_fts5_available(conn):
                conn.execute("DELETE FROM sovereign_retrieval_chunks_fts WHERE knowledge_collection_id = ?", (collection_id,))

            for c in chunks:
                conn.execute(
                    """
                    INSERT INTO sovereign_retrieval_chunks (
                        retrieval_chunk_id, knowledge_collection_id, project_id, workspace_id,
                        source_id, source_revision_id, normalized_document_id, section_id,
                        table_id, chunk_index, chunk_type, normalized_text, token_estimate,
                        token_confidence, character_count, source_locator_json, heading_path,
                        metadata_json, content_digest, chunking_profile_id, chunking_profile_version,
                        generation_id, active, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                    """,
                    (
                        c["retrieval_chunk_id"], c["knowledge_collection_id"], c["project_id"],
                        c["workspace_id"], c["source_id"], c["source_revision_id"],
                        c["normalized_document_id"], c["section_id"], c["table_id"],
                        c["chunk_index"], c["chunk_type"], c["normalized_text"],
                        c["token_estimate"], c["token_confidence"], c["character_count"],
                        json.dumps(c["source_locator"]), c["heading_path"],
                        json.dumps(c["metadata"]), c["content_digest"],
                        c["chunking_profile_id"], c["chunking_profile_version"],
                        generation_id, c["created_at"],
                    ),
                )
                if probe_fts5_available(conn):
                    conn.execute(
                        "INSERT INTO sovereign_retrieval_chunks_fts (retrieval_chunk_id, knowledge_collection_id, normalized_text, heading_path, source_title) VALUES (?, ?, ?, ?, ?)",
                        (
                            c["retrieval_chunk_id"], collection_id,
                            c["normalized_text"], c["heading_path"],
                            source_titles.get(c["source_id"], ""),
                        ),
                    )

            for v in vectors:
                conn.execute(
                    """
                    INSERT INTO sovereign_embedding_vectors (
                        vector_id, retrieval_chunk_id, knowledge_collection_id, source_id,
                        source_revision_id, embedding_profile_id, generation_id,
                        vector_dimension, vector_dtype, normalized, vector_blob,
                        vector_checksum, active, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                    """,
                    (
                        f"vec_{uuid.uuid4().hex[:14]}", v["retrieval_chunk_id"],
                        v["knowledge_collection_id"], v["source_id"], v["source_revision_id"],
                        v["embedding_profile_id"], generation_id, v["vector_dimension"],
                        v["vector_dtype"], 1 if v["normalized"] else 0,
                        v["vector_blob"], v["vector_checksum"], now,
                    ),
                )

            has_vectors = bool(embedding_profile is not None and len(vectors) == len(chunks) and len(chunks) > 0)
            fts_ok = probe_fts5_available(conn)
            kw_state = "ready" if fts_ok else "invalid"
            vec_state = "ready" if has_vectors else "not-indexed"
            hyb_state = "ready" if (fts_ok and has_vectors) else "not-indexed"

            conn.execute(
                "UPDATE sovereign_retrieval_index_generations SET status = 'active', chunk_count = ?, vector_count = ?, activated_at = ? WHERE generation_id = ?",
                (len(chunks), len(vectors), now, generation_id),
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO sovereign_retrieval_index_states (
                    knowledge_collection_id, active_generation_id, chunking_profile_id,
                    embedding_profile_id, chunks_state, keyword_state, vectors_state,
                    hybrid_state, chunk_count, vector_dimension, stale, stale_reason,
                    last_completed_at, updated_at
                ) VALUES (?, ?, ?, ?, 'ready', ?, ?, ?, ?, ?, 0, NULL, ?, ?)
                """,
                (
                    collection_id, generation_id, chunking_profile_id,
                    embedding_profile["embedding_profile_id"] if embedding_profile else None,
                    kw_state, vec_state, hyb_state, len(chunks),
                    int(embedding_profile["vector_dimension"]) if embedding_profile else 0,
                    now, now,
                ),
            )
            conn.execute(
                "INSERT OR REPLACE INTO sovereign_keyword_index_metadata (knowledge_collection_id, engine, fts5_available, indexed_chunk_count, updated_at) VALUES (?, 'fts5', ?, ?, ?)",
                (collection_id, 1 if fts_ok else 0, len(chunks), now),
            )
            if embedding_profile:
                conn.execute(
                    "INSERT OR REPLACE INTO sovereign_vector_index_metadata (knowledge_collection_id, embedding_profile_id, vector_dimension, indexed_vector_count, updated_at) VALUES (?, ?, ?, ?, ?)",
                    (collection_id, embedding_profile["embedding_profile_id"], int(embedding_profile["vector_dimension"]), len(vectors), now),
                )
        return self.get_index_state(collection_id)

    def cleanup_incomplete_generation(self, generation_id: str) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM sovereign_embedding_vectors WHERE generation_id = ? AND active = 0", (generation_id,))
            conn.execute("DELETE FROM sovereign_retrieval_chunks WHERE generation_id = ? AND active = 0", (generation_id,))
            conn.execute("UPDATE sovereign_retrieval_index_generations SET status = 'cancelled' WHERE generation_id = ?", (generation_id,))

    def mark_index_job_interrupted(self, job_id: str, message: str) -> None:
        job = self.get_index_job(job_id)
        if job:
            self.cleanup_incomplete_generation(job["generation_id"])
            self.update_index_job(job_id, state="interrupted", current_stage="interrupted", error_message=message, event_message=message)

    def mark_collection_stale(self, collection_id: str, reason: str) -> None:
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                "UPDATE sovereign_retrieval_index_states SET stale = 1, stale_reason = ?, updated_at = ? WHERE knowledge_collection_id = ?",
                (reason, now, collection_id),
            )

    def get_indexed_revision_ids(self, collection_id: str) -> set[str]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT DISTINCT source_revision_id FROM sovereign_retrieval_chunks WHERE knowledge_collection_id = ? AND active = 1",
                (collection_id,),
            ).fetchall()
            return {r["source_revision_id"] for r in rows}

    # ── Search Queries ───────────────────────────────────────────────────────

    def query_keyword_candidates(
        self,
        *,
        collection_ids: list[str],
        query: str,
        limit: int,
    ) -> list[dict[str, Any]]:
        fts_q = build_safe_fts_query(query)
        if not fts_q or not collection_ids:
            return []
        ph = ",".join("?" for _ in collection_ids)
        with self._connect() as conn:
            if not probe_fts5_available(conn):
                return []
            rows = conn.execute(
                f"""
                SELECT c.*, (-bm25(sovereign_retrieval_chunks_fts)) AS kw_score
                FROM sovereign_retrieval_chunks_fts f
                JOIN sovereign_retrieval_chunks c ON f.retrieval_chunk_id = c.retrieval_chunk_id
                WHERE sovereign_retrieval_chunks_fts MATCH ?
                  AND c.knowledge_collection_id IN ({ph})
                  AND c.active = 1
                ORDER BY kw_score DESC, c.retrieval_chunk_id ASC
                LIMIT ?
                """,
                (fts_q, *collection_ids, limit),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["source_locator"] = json.loads(d.pop("source_locator_json", "{}") or "{}")
                d["metadata"] = json.loads(d.pop("metadata_json", "{}") or "{}")
                out.append(d)
            return out

    def load_active_vectors(
        self,
        *,
        collection_ids: list[str],
        embedding_profile_id: str,
    ) -> list[dict[str, Any]]:
        if not collection_ids:
            return []
        ph = ",".join("?" for _ in collection_ids)
        with self._connect() as conn:
            rows = conn.execute(
                f"""
                SELECT v.vector_blob, v.vector_checksum, v.vector_dimension, c.*
                FROM sovereign_embedding_vectors v
                JOIN sovereign_retrieval_chunks c ON v.retrieval_chunk_id = c.retrieval_chunk_id
                WHERE v.knowledge_collection_id IN ({ph})
                  AND v.embedding_profile_id = ?
                  AND v.active = 1
                  AND c.active = 1
                """,
                (*collection_ids, embedding_profile_id),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["source_locator"] = json.loads(d.pop("source_locator_json", "{}") or "{}")
                d["metadata"] = json.loads(d.pop("metadata_json", "{}") or "{}")
                out.append(d)
            return out

    # ── Benchmarks ───────────────────────────────────────────────────────────

    def record_benchmark(self, **kwargs: Any) -> dict[str, Any]:
        bid = f"sbench_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_search_benchmarks (
                    benchmark_id, knowledge_collection_id, retrieval_mode, query_count,
                    indexing_throughput_cps, embedding_throughput_cps, avg_latency_ms,
                    precision_at_k, recall_at_k, mrr, ndcg, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'completed', ?)
                """,
                (
                    bid, kwargs["knowledge_collection_id"], kwargs["retrieval_mode"],
                    kwargs["query_count"], kwargs.get("indexing_throughput_cps", 0.0),
                    kwargs.get("embedding_throughput_cps", 0.0), kwargs["avg_latency_ms"],
                    kwargs.get("precision_at_k"), kwargs.get("recall_at_k"),
                    kwargs.get("mrr"), kwargs.get("ndcg"), now,
                ),
            )
            row = conn.execute("SELECT * FROM sovereign_search_benchmarks WHERE benchmark_id = ?", (bid,)).fetchone()
            return dict(row)

    def list_benchmarks(self, *, collection_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if collection_id:
                rows = conn.execute("SELECT * FROM sovereign_search_benchmarks WHERE knowledge_collection_id = ? ORDER BY created_at DESC", (collection_id,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM sovereign_search_benchmarks ORDER BY created_at DESC").fetchall()
            return [dict(r) for r in rows]

    def get_benchmark(self, benchmark_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM sovereign_search_benchmarks WHERE benchmark_id = ?", (benchmark_id,)).fetchone()
            return dict(row) if row else None
