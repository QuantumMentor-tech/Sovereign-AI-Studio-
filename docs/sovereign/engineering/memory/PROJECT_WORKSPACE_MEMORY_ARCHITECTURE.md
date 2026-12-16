# Step 60: Project and Workspace Memory Architecture

## Overview
Step 60 introduces durable memory strictly scoped to `project`, `workspace`, or `repository` (`project_id` mandatory, `repository_id` requires `workspace_id`, ownership immutable after creation).

## Guarantees
- **No cross-project or cross-workspace leakage**: Every query and route is scoped to `project_id`.
- **No automatic file scanning, ingestion, embeddings, or RAG**: `future-document-ingestion` remains blocked until Step 61.
- **Core Sovereign security policy precedence**: Project security rules cannot weaken core policy; `approved-command` prohibits raw shell pipelines; `file-role` / `directory-role` require relative paths only.
- **Immutable accepted ADRs**: Accepted architecture decisions cannot be overwritten; supersession creates a linked replacement decision.
- **Staleness & Budget**: Detects stale/invalid references without inferring staleness from age alone; enforces 20% project budget and 30% combined project + user memory cap.
