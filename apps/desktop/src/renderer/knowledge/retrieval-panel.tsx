import React, { useCallback, useEffect, useState } from "react";
import type { EmbeddingModelRecord, EmbeddingProfileRecord } from "../../shared/embedding-contracts.js";
import type { CollectionIndexStateRecord, RetrievalIndexJobRecord } from "../../shared/indexing-contracts.js";
import type { RetrievalBenchmarkRecord } from "../../shared/retrieval-benchmark-contracts.js";
import type { ChunkingProfileRecord, RetrievalMode } from "../../shared/retrieval-contracts.js";
import type { SearchResultRecord } from "../../shared/search-result-contracts.js";

export type RetrievalTab =
  | "Search"
  | "Indexes"
  | "Embedding Models"
  | "Embedding Profiles"
  | "Chunking Profiles"
  | "Indexing Jobs"
  | "Benchmarks"
  | "Retrieval Diagnostics";

const TABS: RetrievalTab[] = [
  "Search",
  "Indexes",
  "Embedding Models",
  "Embedding Profiles",
  "Chunking Profiles",
  "Indexing Jobs",
  "Benchmarks",
  "Retrieval Diagnostics",
];

export interface RetrievalPanelProps {
  collectionId: string;
}

export const RetrievalPanel: React.FC<RetrievalPanelProps> = ({ collectionId }) => {
  const [activeTab, setActiveTab] = useState<RetrievalTab>("Search");
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<RetrievalMode>("hybrid");
  const [results, setResults] = useState<SearchResultRecord[]>([]);
  const [effectiveMode, setEffectiveMode] = useState<string>("hybrid");
  const [warnings, setWarnings] = useState<string[]>([]);
  const [indexState, setIndexState] = useState<CollectionIndexStateRecord | null>(null);
  const [jobs, setJobs] = useState<RetrievalIndexJobRecord[]>([]);
  const [models, setModels] = useState<EmbeddingModelRecord[]>([]);
  const [profiles, setProfiles] = useState<EmbeddingProfileRecord[]>([]);
  const [chunkProfiles, setChunkProfiles] = useState<ChunkingProfileRecord[]>([]);
  const [benchmarks, setBenchmarks] = useState<RetrievalBenchmarkRecord[]>([]);
  const [error, setError] = useState<string | null>(null);

  const loadMetadata = useCallback(async () => {
    const bridge = window.sovereign?.retrieval;
    if (!bridge) return;
    const [stRes, jRes, mRes, pRes, cRes, bRes] = await Promise.all([
      bridge.getCollectionIndexState(collectionId),
      bridge.listIndexJobs({ collection_id: collectionId }),
      bridge.listEmbeddingModels(),
      bridge.listEmbeddingProfiles(),
      bridge.listChunkingProfiles(),
      bridge.listBenchmarks({ collection_id: collectionId }),
    ]);
    if (stRes.ok && stRes.data) setIndexState(stRes.data);
    if (jRes.ok && jRes.data) setJobs(jRes.data.jobs);
    if (mRes.ok && mRes.data) setModels(mRes.data.models);
    if (pRes.ok && pRes.data) setProfiles(pRes.data.profiles);
    if (cRes.ok && cRes.data) setChunkProfiles(cRes.data.profiles);
    if (bRes.ok && bRes.data) setBenchmarks(bRes.data.benchmarks);
  }, [collectionId]);

  useEffect(() => {
    void loadMetadata();
  }, [loadMetadata]);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    const res = await window.sovereign.retrieval.search({
      query,
      retrieval_mode: mode,
      collection_ids: [collectionId],
      top_k: 10,
      include_snippets: true,
    });
    if (res.ok && res.data) {
      setResults(res.data.results);
      setEffectiveMode(res.data.retrieval_mode);
      setWarnings(res.data.warnings);
    } else {
      setError(res.error ?? "Search failed.");
    }
  };

  const handleIndex = async (rebuild = false) => {
    setError(null);
    const fn = rebuild
      ? window.sovereign.retrieval.rebuildCollection
      : window.sovereign.retrieval.indexCollection;
    const res = await fn(collectionId, {
      chunking_profile_id: chunkProfiles[0]?.chunking_profile_id ?? "default-500",
      embedding_profile_id: profiles[0]?.embedding_profile_id ?? null,
    });
    if (res.ok) await loadMetadata();
    else setError(res.error ?? "Indexing failed.");
  };

  return (
    <section aria-label="Local Knowledge Search and Retrieval" style={{ padding: "1rem", display: "flex", flexDirection: "column", gap: "1rem" }}>
      <header>
        <h2>Local Knowledge Search &amp; Indexes</h2>
        <p role="note">
          Local-only keyword, exact vector, and hybrid Reciprocal Rank Fusion search. Queries are
          never logged or sent externally, and no RAG answer generation is performed.
        </p>
      </header>

      <nav aria-label="Retrieval Sections" style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
        {TABS.map((t) => (
          <button key={t} type="button" aria-pressed={activeTab === t} onClick={() => setActiveTab(t)}>
            {t}
          </button>
        ))}
      </nav>

      {error && <div role="alert" style={{ color: "#f87171" }}>{error}</div>}

      {activeTab === "Search" && (
        <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          <form onSubmit={handleSearch} style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
            <input
              aria-label="Search Query"
              placeholder="Search local knowledge..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              required
            />
            <select aria-label="Retrieval Mode" value={mode} onChange={(e) => setMode(e.target.value as RetrievalMode)}>
              <option value="hybrid">Hybrid</option>
              <option value="keyword">Keyword</option>
              <option value="vector">Vector</option>
            </select>
            <button type="submit">Search</button>
          </form>

          {warnings.length > 0 && (
            <div role="status">{warnings.join(" ")}</div>
          )}

          <div>
            <h3>Results ({results.length}) — Mode: {effectiveMode}</h3>
            <ul>
              {results.map((r) => (
                <li key={r.search_result_id} style={{ marginBottom: "0.75rem" }}>
                  <strong>
                    #{r.final_rank} {r.source_title}
                  </strong>{" "}
                  ({r.chunk_type}, rev {r.source_revision_id}, {r.staleness_state})
                  <p style={{ overflowWrap: "anywhere" }}>{r.safe_snippet}</p>
                  <small>
                    Keyword rank: {r.keyword_rank ?? "—"} | Vector rank: {r.vector_rank ?? "—"}
                  </small>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {activeTab === "Indexes" && (
        <div>
          <div style={{ display: "flex", gap: "0.5rem", marginBottom: "0.75rem" }}>
            <button type="button" onClick={() => void handleIndex(false)}>Index Collection</button>
            <button type="button" onClick={() => void handleIndex(true)}>Rebuild Index</button>
          </div>
          {indexState && (
            <p>
              Chunks: {indexState.chunks_state} ({indexState.chunk_count}) | Keyword: {indexState.keyword_state} | Vector: {indexState.vectors_state} | Hybrid: {indexState.hybrid_state} | Stale: {indexState.stale ? "Yes" : "No"}
            </p>
          )}
        </div>
      )}

      {activeTab === "Embedding Models" && (
        <ul>
          {models.map((m) => (
            <li key={m.embedding_model_id}>
              {m.display_name} ({m.adapter_id}, dim {m.vector_dimension}, validated: {m.validated ? "Yes" : "No"})
            </li>
          ))}
        </ul>
      )}

      {activeTab === "Embedding Profiles" && (
        <ul>
          {profiles.map((p) => (
            <li key={p.embedding_profile_id}>
              {p.embedding_profile_id} — {p.pooling_strategy}, dim {p.vector_dimension}, {p.vector_dtype}
            </li>
          ))}
        </ul>
      )}

      {activeTab === "Chunking Profiles" && (
        <ul>
          {chunkProfiles.map((cp) => (
            <li key={cp.chunking_profile_id}>
              {cp.display_name} (target {cp.target_tokens}, max {cp.maximum_tokens}, overlap {cp.overlap_tokens})
            </li>
          ))}
        </ul>
      )}

      {activeTab === "Indexing Jobs" && (
        <ul>
          {jobs.map((j) => (
            <li key={j.job_id}>
              {j.job_id} — {j.state} (chunks: {j.chunks_created}, vectors: {j.vectors_created})
            </li>
          ))}
        </ul>
      )}

      {activeTab === "Benchmarks" && (
        <ul>
          {benchmarks.map((b) => (
            <li key={b.benchmark_id}>
              {b.benchmark_id} ({b.retrieval_mode}) — {b.query_count} queries, avg {b.avg_latency_ms.toFixed(2)} ms
            </li>
          ))}
        </ul>
      )}

      {activeTab === "Retrieval Diagnostics" && (
        <p>Exact cosine similarity over float32 vectors and SQLite FTS5 lexical ranking active locally.</p>
      )}
    </section>
  );
};
