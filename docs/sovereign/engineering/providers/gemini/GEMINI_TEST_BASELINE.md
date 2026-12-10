# Gemini Test Baseline

- Backend fake-server suite (`tests/test_gemini_provider.py`): auth success/failure, paginated model discovery, cache & stale fallback, redirect/malformed/oversized rejection, non-streaming, JSON mode, rate-limit retry, content block (`promptFeedback.blockReason` & `finishReason: SAFETY`), SSE streaming, cancellation, and secret/prompt/output non-persistence.
- Desktop suite (`tests/gemini-provider-ui.test.tsx`): provider card, external-data warning, session credential clearing, connection test, and model refresh.
- Regression suites: OpenAI (`test_openai_provider.py`), Anthropic (`test_anthropic_provider.py`), Gateway (`test_provider_gateway.py`), Foundation (`tests/foundation`).
