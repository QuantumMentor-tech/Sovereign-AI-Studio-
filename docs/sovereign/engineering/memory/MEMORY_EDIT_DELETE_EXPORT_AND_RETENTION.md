# Memory Edit, Delete, Export, and Retention

- **Edit**: Creates a new immutable row in `sovereign_session_memory_item_revisions` with optimistic revision check.
- **Delete**: Marks status `deleted` and removes the item from context and exports immediately without deleting original conversation messages.
- **Export**: Supports sanitized `json` and `markdown` exports excluding deleted items, credentials, and hidden reasoning.
- **Archive**: Archived sessions block new candidate extraction.
