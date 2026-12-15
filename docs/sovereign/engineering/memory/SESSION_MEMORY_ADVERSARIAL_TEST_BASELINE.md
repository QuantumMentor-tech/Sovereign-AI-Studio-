# Session Memory Adversarial Test Baseline (Step 58)

Verified in `services/sovereign-backend/tests/test_session_memory_step58.py` and `apps/desktop/tests/unit/session-memory-step58.test.tsx`:
- Default mode is `history-only`; candidate extraction is blocked until `structured-session-memory` is enabled.
- External-provider extraction is blocked.
- Forbidden memory types (`medical-profile`, `credential`, `hidden-chain-of-thought`, `provider-reasoning`) are blocked.
- API keys, private paths, and `<think>` blocks are filtered/blocked.
- Cross-session reads return empty/None.
- Unresolved conflicting items and deleted items are excluded from context assembly and exports.
- Compaction preserves `original_messages_kept = True`.
- Desktop UI exposes no Global Memory, Cross-Session Search, or Train Model controls.
