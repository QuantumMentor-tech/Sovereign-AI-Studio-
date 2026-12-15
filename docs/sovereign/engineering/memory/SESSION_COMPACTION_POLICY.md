# Session Compaction Policy

- Policies: `manual` (default), `automatic-local`, `disabled`.
- Compaction records the covered message range and creates a bounded summary while keeping `original_messages_kept = 1` (original messages are never deleted during compaction).
