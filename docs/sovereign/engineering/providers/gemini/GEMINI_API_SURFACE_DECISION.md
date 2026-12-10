# Gemini API Surface Decision Record

- **Review Date**: 2026-12-10
- **Selected Production API Surface**: Gemini Developer API REST (`models.list`, `generateContent`, `streamGenerateContent?alt=sse`)
- **Selected API Version**: `v1beta`
- **Authentication Mechanism**: `x-goog-api-key` HTTP header
- **Model Listing**: `GET /v1beta/models` (paginated via `pageToken`)
- **Content Generation**: `POST /v1beta/models/{model}:generateContent`
- **Streaming**: `POST /v1beta/models/{model}:streamGenerateContent?alt=sse`
- **Usage Metadata**: `usageMetadata.{promptTokenCount, candidatesTokenCount, cachedContentTokenCount, totalTokenCount}`
- **Notes on Interactions API**: Google recommends the Interactions API for newer agentic/stateful integrations; isolating REST behind `GeminiTransport` keeps the gateway independent so transport can evolve without touching `ProviderGatewayService` or renderer contracts.
- **Unsupported in Step 41**: Image/audio/video generation, File API upload, File Search, Google Search grounding, code execution, function/tool calling, embeddings.
- **Official Documentation**: https://ai.google.dev/api/generate-content , https://ai.google.dev/api/models
