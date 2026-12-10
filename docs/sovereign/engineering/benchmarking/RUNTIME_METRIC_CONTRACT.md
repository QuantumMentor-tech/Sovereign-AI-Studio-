# Runtime Metric Contract

## Supported Metrics
- `runtime_prepare_ms` (ms)
- `cold_start_ms` (ms)
- `warm_start_ms` (ms)
- `time_to_first_token_ms` (ms)
- `prompt_token_count` (tokens)
- `generated_token_count` (tokens)
- `prompt_tokens_per_second` (tokens/s)
- `generation_tokens_per_second` (tokens/s)
- `total_generation_ms` (ms)
- `cancellation_response_ms` (ms)
- `peak_memory_bytes` (bytes)
- `steady_memory_bytes` (bytes)
- `accelerator_peak_memory_bytes` (bytes)
- `output_limit_respected` (boolean)
- `runtime_cleanup_ms` (ms)

## Confidence Values
- `measured`
- `runtime-reported`
- `estimated`
- `unavailable`

Unavailable metrics are stored as `NULL` (never substituted with `0`).
