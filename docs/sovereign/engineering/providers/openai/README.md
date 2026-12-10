# OpenAI Provider Integration — Phase 7, Step 39

- **Provider ID**: `openai`
- **API Surface**: Chat Completions (`POST /v1/chat/completions`) and Models (`GET /v1/models`)
- **API Version**: `v1`
- **Official Origin**: `https://api.openai.com`
- **Authentication**: `Authorization: Bearer <key>` HTTP header only (session-only in-memory credential)
- **Streaming**: SSE with `stream_options: {"include_usage": true}` and `X-Request-Id` extraction
- **Unsupported in Step 39**: image/audio/video generation, file upload, grounding, code execution, function/tool calling, embedding
