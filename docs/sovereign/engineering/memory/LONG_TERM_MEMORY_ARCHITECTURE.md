# Step 59: User Profile and Long-Term Memory Architecture

## Overview
Step 59 introduces explicit, user-controlled, cross-session long-term memory in Sovereign AI Studio.
It builds on Step 58 (strictly session-scoped memory) while remaining completely separate from Step 26 `user_profile` and `preferences` tables.

## Boundaries
- **User-controlled only**: Memories are created manually, promoted from approved Step 58 session memories, confirmed from suggestions, or imported after preview.
- **No silent capture**: Conversations are never silently converted into permanent memory.
- **No prohibited categories or secrets**: Passwords, API keys, private keys, tokens, recovery codes, hidden chain-of-thought, provider reasoning, and sensitive profile categories (medical, legal, financial, political, religious, biometric, criminal) are blocked.
- **Bounded context budgeting**: Default 15% of context window, hard cap 25%.
- **Transparency**: Every context inclusion creates a `sovereign_long_term_memory_use_records` entry with memory ID, revision, token estimate, and selection reason.
- **Out of scope**: Project/workspace memory, document ingestion, embeddings, vector search, RAG, and model training.
