# Local Session Architecture

**Phase 6, Step 35**

## 1. Database Schema (Migration v10)

`v0010_prompt_context_sessions.py` creates 5 additive tables:

- `sovereign_prompt_templates`
- `sovereign_generation_presets`
- `sovereign_generation_sessions`
- `sovereign_session_messages` (`UNIQUE(session_id, sequence_number)`)
- `sovereign_session_generation_runs` (safe metadata only — never stores prompt or response text)

## 2. One-Shot Generation Flow (`models.generate-session-response` v1.0)

1. Validate session (active, message/byte limits not reached), model (active & available), profile (belongs to model, not archived), and preset compatibility.
2. Save the user message and start a `running` generation run transactionally before inference.
3. Plan context deterministically and verify budget.
4. Execute one-shot local inference via `RuntimeCoordinator.generate_once()`.
5. On completion: save one committed `assistant` message, mark run `succeeded`, and bump session revision.
6. On failure or cancellation: preserve the committed user message, never persist partial output, and record safe failure metadata.
