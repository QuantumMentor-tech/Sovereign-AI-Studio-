# ADR-008: Memory and RAG

**Status:** Accepted for architecture blueprint
**Date:** 2026-08-03

## Context

Sovereign AI Studio needs memory (conversation, long-term, project, agent working memory)
and knowledge retrieval (RAG over user documents). Privacy is critical: user documents
must not leave the machine without consent. Vector storage must not require an external
service. The vector implementation must be replaceable without changing the retrieval interface.

## Decision

Use a **local-first retrieval architecture** with a **replaceable vector store adapter**.
Default implementation uses SQLite-backed document metadata and a local file-based or
SQLite-compatible vector index. Hybrid retrieval combines keyword search (SQLite FTS5)
with vector similarity search.

No external vector database is required. No cloud embedding service is required by default.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Pinecone / Weaviate / Qdrant (hosted) | External service — incompatible with local-first strategy |
| ChromaDB (local) | Valid option — deferred to implementation phase; replaceable via adapter |
| FAISS (local) | Valid option — deferred to implementation phase; replaceable via adapter |
| OpenAI embeddings API | Sends user content to external service — opt-in only, not default |
| No vector search (keyword only) | Retrieval quality significantly lower for semantic queries |

## Benefits

- User documents never leave the machine by default
- Vector store is independently replaceable without changing retrieval service interface
- SQLite FTS5 provides keyword search at zero additional dependency
- Hybrid search (keyword + vector) improves retrieval quality
- Local embedding model avoids external API calls for default usage
- Replaceable adapter enables future evaluation of ChromaDB, FAISS, etc.

## Memory Privacy Rules

- Long-term memory requires explicit user save action (not automatic)
- All memory is inspectable, editable, and deletable
- Memory deletion is hard-delete (not soft-delete) — immediate and complete
- Sensitive memory entries carry classification labels
- Memory is never transmitted to external providers without explicit policy approval

## Validation Plan

- Phase 8: Memory deletion verification — data not recoverable after delete
- Phase 8: Ingestion pipeline test — document chunked and indexed locally
- Phase 8: Retrieval quality test — relevant results returned for test queries
- Phase 8: Privacy test — no user document content in any external request during retrieval

## Revisit Conditions

- Local vector performance is insufficient for large knowledge collections (>100k chunks)
  → evaluate ChromaDB or FAISS as drop-in replacements via adapter
- Embedding model quality is insufficient → evaluate alternative local models
