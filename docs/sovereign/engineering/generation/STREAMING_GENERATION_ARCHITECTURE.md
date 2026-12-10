# Streaming Generation Architecture

**Phase 6, Step 36**

## 1. Database Migration (v11)

`v0011_streaming_generation_controls.py` adds telemetry columns (`time_to_first_token_ms`, `tokens_per_second`, `output_character_count`) to `sovereign_session_generation_runs` and creates `sovereign_generation_stream_metadata`. No delta events or partial text are persisted in SQLite.

## 2. Output Limits & Finish Reasons

- Max generated tokens: `2,048`
- Max assembled UTF-8 text: `256 KiB`
- Max generation duration: `600s`
- Max inactivity before timeout: `120s`
- Finish reasons include `completed`, `maximum-tokens`, `output-limit`, `cancelled`, `timeout`, and `runtime-error`.
