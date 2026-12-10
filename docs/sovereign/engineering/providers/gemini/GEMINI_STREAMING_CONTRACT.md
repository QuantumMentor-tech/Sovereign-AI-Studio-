# Gemini Streaming Contract

- Backend-owned SSE via `POST /v1beta/models/{model}:streamGenerateContent?alt=sse`.
- Bounds: 256 KiB raw frame, 16 KiB normalized delta, 1 MiB assembled output, 120s inactivity / 600s total.
- Emits ordered `ProviderStreamEvent` (`started`, `delta`, `usage`, `completed`) and aborts on `ProviderCancellationToken`.
