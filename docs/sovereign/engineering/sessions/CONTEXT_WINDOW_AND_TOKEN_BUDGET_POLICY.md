# Context Window and Token Budget Policy

**Phase 6, Step 35**

## 1. Token Estimation Precedence

1. Verified local tokenizer capability from prepared runtime (`verified`)
2. Safe tokenizer metadata with installed trusted tokenizer (`reported`)
3. Runtime adapter estimation method (`reported`)
4. Conservative UTF-8 fallback: `ceil(UTF-8 byte length / 3)` (`inferred`)

Remote tokenizer services are never contacted.

## 2. Context Strategies & Budgeting

- Strategies: `automatic-window`, `recent-messages`, `manual-selection`
- Effective context limit: `min(model_context_length, profile_context_size)` (or `profile_context_size` when model metadata is unavailable)
- Safety reserve: at least 5% of `effective_context_limit`
- Usable budget: `effective_context_limit - reserved_generation_tokens - adapter_overhead - safety_reserve`
- Deterministic chronological ordering; never splits messages in half; always preserves system instruction and newest user message; excludes complete older messages without deleting them.
