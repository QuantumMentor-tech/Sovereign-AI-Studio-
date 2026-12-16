# Step 62: Embedding, Vector, Keyword, and Hybrid Search

## Overview
Step 62 converts active ingested Step 61 source revisions into deterministic local retrieval indexes:
- **Chunking**: Deterministic format-aware chunking (`default-500`, `compact-250`) preserving headings, code blocks, table headers, and citation locators.
- **Keyword Index**: Local SQLite FTS5 (`sovereign_retrieval_chunks_fts`) with lexical BM25 ranking and escaped snippets.
- **Local Embeddings & Vector Index**: Local-only embedding adapters (`local-transformers-embedding`, `local-sentence-embedding`, `test-deterministic-embedding` for tests), strict `float32` L2 normalization, NaN/Inf/zero-norm rejection, SHA-256 vector checksums, and exact cosine similarity.
- **Hybrid Ranking**: Deterministic Reciprocal Rank Fusion (RRF, `k=60`) with transparent rank explanations and honest fallback to keyword search when vector indexing is unavailable.
- **Privacy & Isolation**: Mandatory ownership filtering, no query logging, no external embeddings, no RAG answer generation.
