"""
Service layer for Step 62: Embedding, Vector, Keyword, and Hybrid Search.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from sovereign_backend.database.connection import open_connection
from sovereign_backend.knowledge.repository import KnowledgeRepository
from sovereign_backend.retrieval.benchmarks.runner import run_local_search_benchmark
from sovereign_backend.retrieval.deduplication import deduplicate_ranked_candidates
from sovereign_backend.retrieval.embeddings.adapter_registry import EmbeddingAdapterRegistry
from sovereign_backend.retrieval.embeddings.model_validation import validate_embedding_model_record
from sovereign_backend.retrieval.embeddings.profiles import validate_embedding_profile_params
from sovereign_backend.retrieval.embeddings.vector_validation import (
    deserialize_float32_vector,
    validate_and_normalize_vector,
)
from sovereign_backend.retrieval.filters import validate_metadata_filters
from sovereign_backend.retrieval.indexing.cancellation import IndexCancelledError
from sovereign_backend.retrieval.indexing.coordinator import build_generation_artifacts
from sovereign_backend.retrieval.indexing.recovery import recover_interrupted_index_jobs
from sovereign_backend.retrieval.indexing.staleness import check_index_staleness
from sovereign_backend.retrieval.indexing.state_machine import validate_index_job_transition
from sovereign_backend.retrieval.models import TERMINAL_INDEX_JOB_STATES, utc_now_iso
from sovereign_backend.retrieval.policy import RetrievalPolicyError, validate_search_bounds
from sovereign_backend.retrieval.repository import RetrievalRepository
from sovereign_backend.retrieval.results import format_search_result
from sovereign_backend.retrieval.search.explanations import build_result_explanation
from sovereign_backend.retrieval.search.hybrid import combine_hybrid_rankings
from sovereign_backend.retrieval.search.ranking import sort_ranked_entries
from sovereign_backend.retrieval.search.vector import exact_cosine_similarity

logger = logging.getLogger(__name__)


class RetrievalService:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.repo = RetrievalRepository(self.db_path)
        self.knowledge_repo = KnowledgeRepository(self.db_path)
        self.adapters = EmbeddingAdapterRegistry()

    def recover_on_startup(self) -> int:
        return recover_interrupted_index_jobs(self.repo)

    # ── Profiles & Embedding Models ──────────────────────────────────────────

    def list_chunking_profiles(self) -> list[dict[str, Any]]:
        return self.repo.list_chunking_profiles()

    def list_hybrid_profiles(self) -> list[dict[str, Any]]:
        return self.repo.list_hybrid_profiles()

    def register_embedding_model(self, **kwargs: Any) -> dict[str, Any]:
        adapter = self.adapters.get(kwargs["adapter_id"])
        kwargs["is_test_adapter"] = adapter.is_test_only
        return self.repo.register_embedding_model(**kwargs)

    def list_embedding_models(self) -> list[dict[str, Any]]:
        return self.repo.list_embedding_models()

    def validate_embedding_model(self, model_id: str) -> dict[str, Any]:
        model = self.repo.get_embedding_model(model_id)
        if model is None:
            raise KeyError(f"Embedding model '{model_id}' not found.")
        res = validate_embedding_model_record(model, self.adapters)
        updated = self.repo.mark_embedding_model_validated(model_id, bool(res["valid"]))
        logger.info('{"event": "embedding model validated", "model_id": "%s", "valid": %s}', model_id, str(res["valid"]).lower())
        return {"model": updated, "validation": res}

    def list_embedding_profiles(self) -> list[dict[str, Any]]:
        return self.repo.list_embedding_profiles()

    def create_embedding_profile(self, **kwargs: Any) -> dict[str, Any]:
        model = self.repo.get_embedding_model(kwargs["embedding_model_id"])
        if model is None:
            raise KeyError(f"Embedding model '{kwargs['embedding_model_id']}' not found.")
        if not model["user_approved"]:
            raise RetrievalPolicyError("Embedding model must be approved by the user before creating a profile.")
        validate_embedding_profile_params(
            pooling_strategy=kwargs.get("pooling_strategy", "mean-pooling"),
            vector_dtype=kwargs.get("vector_dtype", "float32"),
            vector_dimension=int(model["vector_dimension"]),
            maximum_input_tokens=int(model["maximum_input_tokens"]),
            batch_size=int(kwargs.get("batch_size", 16)),
        )
        prof = self.repo.create_embedding_profile(
            **{
                **kwargs,
                "model_revision": model["model_revision"],
                "adapter_id": model["adapter_id"],
                "tokenizer_id": model["tokenizer_id"],
                "vector_dimension": model["vector_dimension"],
                "maximum_input_tokens": model["maximum_input_tokens"],
            }
        )
        logger.info('{"event": "embedding profile created", "profile_id": "%s"}', prof["embedding_profile_id"])
        return prof

    def update_embedding_profile(self, profile_id: str, **fields: Any) -> dict[str, Any]:
        return self.repo.update_embedding_profile(profile_id, **fields)

    # ── Indexing & Rebuild ───────────────────────────────────────────────────

    def get_collection_index_state(self, collection_id: str) -> dict[str, Any]:
        state = self.repo.get_index_state(collection_id)
        sources = self.knowledge_repo.list_sources(collection_id)
        indexed_revs = self.repo.get_indexed_revision_ids(collection_id)
        stale, reason = check_index_staleness(
            index_state=state,
            active_sources=sources,
            indexed_revision_ids=indexed_revs,
        )
        if stale and not state["stale"]:
            self.repo.mark_collection_stale(collection_id, reason or "Source revisions changed.")
            state = self.repo.get_index_state(collection_id)
            logger.info('{"event": "index marked stale", "collection_id": "%s"}', collection_id)
        return state

    def index_collection(
        self,
        collection_id: str,
        *,
        chunking_profile_id: str = "default-500",
        embedding_profile_id: str | None = None,
        rebuild: bool = False,
        simulate_cancel: bool = False,
    ) -> dict[str, Any]:
        col = self.knowledge_repo.get_collection(collection_id)
        if col is None:
            raise KeyError(f"Collection '{collection_id}' not found.")
        if col["status"] != "active":
            raise RetrievalPolicyError("Cannot index an archived or deleted collection.")

        c_prof = self.repo.get_chunking_profile(chunking_profile_id)
        if c_prof is None:
            raise ValueError(f"Chunking profile '{chunking_profile_id}' not found.")

        e_prof = None
        if embedding_profile_id:
            e_prof = self.repo.get_embedding_profile(embedding_profile_id)
            if e_prof is None:
                raise ValueError(f"Embedding profile '{embedding_profile_id}' not found.")

        gen_id, job = self.repo.create_generation_and_job(
            collection_id=collection_id,
            chunking_profile_id=chunking_profile_id,
            embedding_profile_id=embedding_profile_id,
            job_type="rebuild" if rebuild else "index",
        )
        logger.info('{"event": "indexing started", "job_id": "%s"}', job["job_id"])

        try:
            validate_index_job_transition(job["state"], "validating")
            job = self.repo.update_index_job(job["job_id"], state="validating", current_stage="validating")

            # Gather active ingested sources, active revisions, documents, sections, tables
            sources = [s for s in self.knowledge_repo.list_sources(collection_id) if s.get("status") == "ingested" and s.get("active_revision_id")]
            sources_with_content: list[dict[str, Any]] = []
            with open_connection(self.db_path) as conn:
                for src in sources:
                    rev_id = src["active_revision_id"]
                    rev = self.knowledge_repo.get_revision(rev_id)
                    doc_row = conn.execute("SELECT * FROM sovereign_normalized_documents WHERE source_revision_id = ?", (rev_id,)).fetchone()
                    if not rev or not doc_row:
                        continue
                    sources_with_content.append({
                        "source": src,
                        "revision": rev,
                        "document": dict(doc_row),
                        "sections": self.knowledge_repo.list_sections(rev_id),
                        "tables": self.knowledge_repo.list_tables(rev_id),
                    })

            validate_index_job_transition(job["state"], "chunking")
            job = self.repo.update_index_job(job["job_id"], state="chunking", current_stage="chunking")

            def _is_cancelled() -> bool:
                latest = self.repo.get_index_job(job["job_id"])
                return bool(simulate_cancel or (latest and latest["cancel_requested"]))

            artifacts = build_generation_artifacts(
                collection=col,
                sources_with_content=sources_with_content,
                chunking_profile=c_prof,
                embedding_profile=e_prof,
                adapter_registry=self.adapters,
                generation_id=gen_id,
                created_at=utc_now_iso(),
                cancel_check=_is_cancelled,
            )

            validate_index_job_transition(job["state"], "keyword-indexing")
            job = self.repo.update_index_job(
                job["job_id"],
                state="keyword-indexing",
                current_stage="keyword-indexing",
                chunks_created=len(artifacts["chunks"]),
            )
            if e_prof is not None:
                validate_index_job_transition(job["state"], "embedding")
                job = self.repo.update_index_job(job["job_id"], state="embedding", current_stage="embedding")
                validate_index_job_transition(job["state"], "vector-persisting")
                job = self.repo.update_index_job(
                    job["job_id"],
                    state="vector-persisting",
                    current_stage="vector-persisting",
                    vectors_created=len(artifacts["vectors"]),
                )

            validate_index_job_transition(job["state"], "verifying")
            job = self.repo.update_index_job(job["job_id"], state="verifying", current_stage="verifying")

            state = self.repo.activate_generation(
                collection_id=collection_id,
                generation_id=gen_id,
                chunking_profile_id=chunking_profile_id,
                embedding_profile=e_prof,
                chunks=artifacts["chunks"],
                source_titles=artifacts["source_titles"],
                vectors=artifacts["vectors"],
            )

            validate_index_job_transition(job["state"], "finalizing")
            job = self.repo.update_index_job(job["job_id"], state="finalizing", current_stage="finalizing")
            validate_index_job_transition(job["state"], "completed")
            job = self.repo.update_index_job(job["job_id"], state="completed", current_stage="completed", event_message="Index generation activated")
            logger.info('{"event": "index generation activated", "generation_id": "%s"}', gen_id)
            return {"job": job, "index_state": state}

        except IndexCancelledError as exc:
            self.repo.cleanup_incomplete_generation(gen_id)
            job = self.repo.update_index_job(job["job_id"], state="cancelled", current_stage="cancelled", error_message=str(exc), cancel_requested=True)
            logger.info('{"event": "indexing cancelled", "job_id": "%s"}', job["job_id"])
            return {"job": job, "index_state": self.repo.get_index_state(collection_id)}
        except Exception as exc:
            self.repo.cleanup_incomplete_generation(gen_id)
            self.repo.update_index_job(job["job_id"], state="failed", current_stage="failed", error_message=str(exc))
            logger.info('{"event": "indexing failed", "job_id": "%s"}', job["job_id"])
            raise

    def list_index_jobs(self, *, collection_id: str | None = None) -> list[dict[str, Any]]:
        return self.repo.list_index_jobs(collection_id=collection_id)

    def get_index_job(self, job_id: str) -> dict[str, Any] | None:
        return self.repo.get_index_job(job_id)

    def cancel_index_job(self, job_id: str) -> dict[str, Any]:
        job = self.repo.get_index_job(job_id)
        if job is None:
            raise KeyError(f"Index job '{job_id}' not found.")
        if job["state"] in TERMINAL_INDEX_JOB_STATES:
            raise ValueError(f"Cannot cancel index job in terminal state '{job['state']}'.")
        self.repo.cleanup_incomplete_generation(job["generation_id"])
        return self.repo.update_index_job(job_id, state="cancelled", current_stage="cancelled", cancel_requested=True)

    # ── Search (Keyword, Vector, Hybrid) ─────────────────────────────────────

    def search(
        self,
        *,
        query: str,
        collection_ids: list[str],
        retrieval_mode: str = "hybrid",
        project_id: str | None = None,
        workspace_id: str | None = None,
        metadata_filters: dict[str, Any] | None = None,
        top_k: int = 10,
        minimum_score: float = 0.0,
        include_snippets: bool = True,
        timeout_seconds: int = 10,
    ) -> dict[str, Any]:
        clean_q, mode, k, _ = validate_search_bounds(
            query=query,
            retrieval_mode=retrieval_mode,
            collection_ids=collection_ids,
            top_k=top_k,
            timeout_seconds=timeout_seconds,
        )
        filters = validate_metadata_filters(metadata_filters)

        # Ownership & collection-state validation (never leak across projects/workspaces/archived)
        authorized_cols: list[str] = []
        col_states: dict[str, dict[str, Any]] = {}
        for cid in collection_ids:
            col = self.knowledge_repo.get_collection(cid)
            if col is None or col["status"] != "active":
                continue
            if col["scope"] == "project" and project_id and col["project_id"] != project_id:
                raise RetrievalPolicyError("Cross-project search is forbidden.")
            if col["scope"] == "workspace":
                if project_id and col["project_id"] != project_id:
                    raise RetrievalPolicyError("Cross-project search is forbidden.")
                if workspace_id and col["workspace_id"] != workspace_id:
                    raise RetrievalPolicyError("Cross-workspace search is forbidden.")
            authorized_cols.append(cid)
            col_states[cid] = self.get_collection_index_state(cid)

        if not authorized_cols:
            return {"retrieval_mode": mode, "results": [], "total": 0, "warnings": ["No active authorized collections."]}

        source_cache: dict[str, dict[str, Any]] = {}
        for cid in authorized_cols:
            for src in self.knowledge_repo.list_sources(cid):
                source_cache[src["source_id"]] = src

        def _passes_filters(chunk: dict[str, Any]) -> bool:
            src = source_cache.get(chunk["source_id"])
            if not src or src.get("status") != "ingested":
                return False
            if chunk["source_revision_id"] != src.get("active_revision_id"):
                return False
            if "source_id" in filters and chunk["source_id"] not in filters["source_id"]:
                return False
            if "source_type" in filters and src.get("source_type") not in filters["source_type"]:
                return False
            if "source_format" in filters and src.get("detected_format") not in filters["source_format"]:
                return False
            if "chunk_type" in filters and chunk["chunk_type"] not in filters["chunk_type"]:
                return False
            return True

        keyword_hits: list[dict[str, Any]] = []
        if mode in {"keyword", "hybrid"}:
            raw_kw = self.repo.query_keyword_candidates(collection_ids=authorized_cols, query=clean_q, limit=k * 4)
            for row in raw_kw:
                if _passes_filters(row):
                    keyword_hits.append({**row, "keyword_score": float(row.get("kw_score") or 0.0)})
            keyword_hits = sort_ranked_entries(keyword_hits, "keyword_score")

        vector_hits: list[dict[str, Any]] = []
        warnings: list[str] = []
        if mode in {"vector", "hybrid"}:
            # Resolve embedding profiles from authorized collections
            eprof_ids = {st["embedding_profile_id"] for st in col_states.values() if st.get("embedding_profile_id") and st.get("vectors_state") == "ready" and not st.get("stale")}
            if not eprof_ids:
                if mode == "vector":
                    raise RetrievalPolicyError("Vector index is not ready or is stale.")
                warnings.append("Vector index unavailable or stale; falling back honestly to keyword search.")
                mode = "keyword"
            else:
                for epid in eprof_ids:
                    eprof = self.repo.get_embedding_profile(epid)
                    if not eprof:
                        continue
                    adapter = self.adapters.get(eprof["adapter_id"])
                    adapter.prepare(eprof)
                    q_res = adapter.embed_query(clean_q, eprof)
                    q_vec = validate_and_normalize_vector(
                        q_res.vectors[0],
                        expected_dim=int(eprof["vector_dimension"]),
                        normalize=bool(eprof["normalize_vectors"]),
                    )
                    cols_for_prof = [cid for cid, st in col_states.items() if st.get("embedding_profile_id") == epid]
                    rows = self.repo.load_active_vectors(collection_ids=cols_for_prof, embedding_profile_id=epid)
                    for r in rows:
                        if not _passes_filters(r):
                            continue
                        d_vec = deserialize_float32_vector(r["vector_blob"], int(r["vector_dimension"]), r["vector_checksum"])
                        sim = exact_cosine_similarity(q_vec, d_vec)
                        if sim >= minimum_score:
                            vector_hits.append({**r, "vector_score": sim})
                vector_hits = sort_ranked_entries(vector_hits, "vector_score")

        if mode == "keyword":
            ranked = [{**h, "keyword_rank": idx + 1} for idx, h in enumerate(keyword_hits)]
        elif mode == "vector":
            ranked = [{**h, "vector_rank": idx + 1} for idx, h in enumerate(vector_hits)]
        else:
            ranked = combine_hybrid_rankings(keyword_hits=keyword_hits, vector_hits=vector_hits)

        deduped = deduplicate_ranked_candidates(ranked, top_k=k)
        results = []
        for idx, cand in enumerate(deduped, start=1):
            src = source_cache[cand["source_id"]]
            st = col_states[cand["knowledge_collection_id"]]
            staleness = "stale" if st.get("stale") else "current"
            expl = build_result_explanation(
                retrieval_mode=mode,
                source_title=src["safe_name"],
                source_revision_id=cand["source_revision_id"],
                locator=cand.get("source_locator") or {},
                keyword_rank=cand.get("keyword_rank"),
                vector_rank=cand.get("vector_rank"),
                final_rank=idx,
            )
            results.append(
                format_search_result(
                    chunk=cand,
                    source=src,
                    final_rank=idx,
                    staleness_state=staleness,
                    explanation=expl,
                    keyword_score=cand.get("keyword_score"),
                    vector_score=cand.get("vector_score"),
                    hybrid_score=cand.get("hybrid_score"),
                    keyword_rank=cand.get("keyword_rank"),
                    vector_rank=cand.get("vector_rank"),
                    include_snippet=include_snippets,
                )
            )

        # Metadata-only observability: never log query text or snippets
        logger.info('{"event": "search executed", "mode": "%s", "result_count": %d}', mode, len(results))
        return {"retrieval_mode": mode, "results": results, "total": len(results), "warnings": warnings}

    # ── Benchmarks ───────────────────────────────────────────────────────────

    def run_benchmark(
        self,
        *,
        collection_id: str,
        retrieval_mode: str = "hybrid",
        queries: list[dict[str, Any]],
        top_k: int = 10,
    ) -> dict[str, Any]:
        logger.info('{"event": "benchmark started", "collection_id": "%s", "mode": "%s"}', collection_id, retrieval_mode)
        summary = run_local_search_benchmark(
            queries=queries,
            search_fn=lambda q_txt: self.search(
                query=q_txt,
                collection_ids=[collection_id],
                retrieval_mode=retrieval_mode,
                top_k=top_k,
            )["results"],
            top_k=top_k,
        )
        rec = self.repo.record_benchmark(
            knowledge_collection_id=collection_id,
            retrieval_mode=retrieval_mode,
            **summary,
        )
        logger.info('{"event": "benchmark completed", "benchmark_id": "%s"}', rec["benchmark_id"])
        return rec

    def list_benchmarks(self, *, collection_id: str | None = None) -> list[dict[str, Any]]:
        return self.repo.list_benchmarks(collection_id=collection_id)

    def get_benchmark(self, benchmark_id: str) -> dict[str, Any] | None:
        return self.repo.get_benchmark(benchmark_id)
