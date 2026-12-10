# DeepSeek Streaming Contract

- Incremental SSE parsing on `POST /v1/chat/completions` with `stream_options: {"include_usage": true}`.
- Discards `delta.reasoning_content` immediately; forwards only `delta.content` final-answer text deltas with monotonic sequence numbers.
- Bounds: 256 KiB frame, 1 MiB assembled response, cancellation via `ProviderCancellationToken`.
