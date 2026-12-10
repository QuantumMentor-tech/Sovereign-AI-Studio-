# Anthropic Provider Integration — Phase 7, Step 40

- **Provider ID**: `anthropic`
- **API Surface**: Messages API (`POST /v1/messages`) and Models (`GET /v1/models`)
- **API Version**: `2023-06-01`
- **Official Origin**: `https://api.anthropic.com`
- **Authentication**: `x-api-key` + `anthropic-version` HTTP headers only (session-only in-memory credential)
- **System Mapping**: Mapped to top-level `system` parameter
- **Streaming**: SSE (`message_start`, `content_block_delta` text_delta only, `message_delta`, `message_stop`) with `request-id` extraction; `thinking`/`thinking_delta` blocks excluded
- **Unsupported in Step 40**: image/audio/video generation, file upload, grounding, code execution, function/tool calling, embedding
