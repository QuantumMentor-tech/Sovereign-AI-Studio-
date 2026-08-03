# Memory, RAG, and Knowledge Architecture

> **Status:** Blueprint — Phase 1 Step 5

---

## 1. Memory Types

| Type | Scope | Persistence | User-Controlled | Default |
|---|---|---|---|---|
| Conversation Memory | Active session | Session lifetime | Yes — clear at session end | Auto |
| User-Approved Long-Term Memory | All sessions | Until user deletes | Yes — explicit save required | Off |
| Project Memory | Project workspace | Project lifetime | Yes — with project | Auto |
| Agent Working Memory | One workflow | Workflow lifetime | Yes — cleared after workflow | Auto |
| Knowledge Collections | Project or global | Until user deletes | Yes — explicit management | Off |

---

## 2. Memory Principles

- Memory is NOT automatically permanent
- Long-term memory requires explicit user action to save
- All memory is inspectable — users can see what is stored
- All memory is editable — users can correct or update entries
- All memory is deletable — deletion is immediate and complete
- All memory has provenance — source, timestamp, session ID
- Sensitive memory has classification — users see sensitivity labels
- Agents receive minimum required memory — not full memory access

---

## 3. Document Ingestion Pipeline

```mermaid
flowchart TD
    A["User selects document(s)"]
    B["Intake: detect type\n(PDF, DOCX, MD, TXT, code)"]
    C["Extract text and metadata"]
    D["Classify sensitivity\n(PII, code, confidential)"]
    E["Chunk text\n(semantic or fixed-size)"]
    F["Generate embeddings\n(local model, or approved external)"]
    G["Index chunks\n(vector + keyword)"]
    H["Store metadata\nin knowledge collection registry"]
    I["Confirm to user:\ncollection ready for retrieval"]

    A --> B --> C --> D --> E --> F --> G --> H --> I

    D -->|high sensitivity| J["Show sensitivity warning\nto user before indexing"]
    J --> E
```

---

## 4. Retrieval Pipeline

```mermaid
flowchart TD
    Q["Query from agent\nor user"]
    KW["Keyword search\n(BM25 or SQLite FTS)"]
    VS["Vector search\n(cosine similarity)"]
    MRG["Merge and deduplicate results"]
    RR["Reranker\n(local model or heuristic)"]
    TOP["Select top-K candidates"]
    CITE["Attach source citations\n(document, page, chunk)"]
    PROV["Record retrieval provenance\n(what was retrieved for this query)"]
    RES["Return to agent\nwith citations"]

    Q --> KW
    Q --> VS
    KW --> MRG
    VS --> MRG
    MRG --> RR --> TOP --> CITE --> PROV --> RES
```

---

## 5. Retrieval Architecture Choices

| Component | First Strategy | Rationale |
|---|---|---|
| Vector store | SQLite-compatible local index | No external dependency; replaceable |
| Embedding model | Local embedding model | Privacy — no user content sent externally by default |
| Keyword search | SQLite FTS5 | Built into SQLite; no additional dependency |
| Reranker | Local model or heuristic scoring | Avoids external service requirement |
| Chunking | Semantic chunking where possible | Better retrieval quality |

The vector store adapter is replaceable — future alternatives (Chroma, FAISS, etc.) can be
swapped without changing the retrieval service interface.

---

## 6. Memory Retention and Privacy Rules

| Memory Type | Default Retention | Stored Where | Privacy Risk | User Control |
|---|---|---|---|---|
| Conversation memory | Session only | In-memory | Low | Clear anytime |
| Long-term memory | Until deleted | SQLite + encrypted where sensitive | Medium | Inspect, edit, delete |
| Project memory | Project lifetime | SQLite | Low–Medium | With project deletion |
| Knowledge collections | Until deleted | SQLite metadata + filesystem index | Medium | Delete collection |
| Embedding vectors | Until collection deleted | Filesystem index | Low | With collection |

**Deletion contract:**
- Memory deletion removes SQLite records immediately (hard delete)
- Embedding vectors deleted from index
- Filesystem index rebuilt or updated on deletion
- Deletion confirmed to user after completion

---

## 7. Memory Flow Diagram

```mermaid
graph LR
    subgraph "Memory Service"
        CM["Conversation Memory\n(session-scoped)"]
        LTM["Long-Term Memory\n(user-approved)"]
        PM["Project Memory\n(project-scoped)"]
        AWM["Agent Working Memory\n(workflow-scoped)"]
    end

    subgraph "Knowledge Service"
        KC["Knowledge Collections\n(user-managed)"]
        VI["Vector Index\n(local adapter)"]
        KWI["Keyword Index\n(SQLite FTS)"]
    end

    subgraph "Retrieval Service"
        RS["Retrieval Pipeline\n(hybrid search + rerank)"]
    end

    AG["Agent"] --> CM
    AG --> LTM
    AG --> PM
    AG --> AWM
    AG --> RS
    RS --> KC
    RS --> VI
    RS --> KWI
    KC --> VI
    KC --> KWI
```

---

## 8. Source Citation Requirements

The Research agent and any RAG-enabled agent must:
- Attach source document, page/section, and chunk reference to every retrieved fact
- Clearly indicate when a statement is retrieved versus generated
- Disclose when source coverage is incomplete or uncertain
- Never present retrieved information as the agent's own original knowledge
- Record retrieval provenance in the audit store for the task
