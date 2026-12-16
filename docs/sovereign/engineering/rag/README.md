# Step 63: RAG Context Assembly, Citations, and Memory Controls (Phase 10 Complete / Internal Alpha)

## Overview
Step 63 connects Phase 10's Session Memory (Step 58), Long-Term User Memory (Step 59), Project & Workspace Memory (Step 60), Local Knowledge Collections & Ingestion (Step 61), and Hybrid Search (Step 62) into a grounded, citation-validated RAG pipeline.

## Key Guarantees
- **Manual by default**: `default_rag_mode = "manual"`; never silently enables automatic retrieval or external providers.
- **Untrusted evidence boundary**: All retrieved content carries `trust_level = "untrusted-retrieved"` and is isolated from system instructions; prompt-injection attempts (`ignore previous instructions`, `reveal system prompt`, `override security`, etc.) are classified and blocked.
- **Citation integrity**: Per-run labels (`S1`, `S2`, ...) bind strictly to active source revisions; fabricated labels and inactive/removed revisions fail validation.
- **External transfer governance**: `automatic-with-approved-external` requires a secret/path-scanned transfer preview bound to an exact `evidence_digest` and explicit user approval.
- **No ForgeMind/NanoText-Core modifications**: ForgeMind remains completely isolated.
