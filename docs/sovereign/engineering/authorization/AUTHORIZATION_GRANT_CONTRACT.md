# Authorization Grant Contract (Step 48)

- Grants are **single-use** (`single_use = true`) and transition `active -> consumed` when Step 49 accepts execution.
- Consumed grants cannot be reused; cross-step/cross-agent/cross-skill consumption is rejected.
