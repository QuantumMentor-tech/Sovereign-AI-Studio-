# Research Source and Evidence Model

- **Source Sets**: Scoped to `project_id` / `workspace_id`, capped at 100 sources per set (`active` / `archived`).
- **Sources**: Store normalized/display URL, hostname, title, description, author, published/modified/retrieved timestamps, MIME type, SHA-256 content digest, extraction confidence, freshness, robots state, and citation state.
- **Evidence**: Links a `source_id` and `claim_id` with textual `support_type` (`supports`, `contradicts`, `context`, `uncertain`) and confidence.
- **Comparison**: Transparently reports agreements, disagreements, date differences, scope differences, and evidence gaps without hidden truth scores.
