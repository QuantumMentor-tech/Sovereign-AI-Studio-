# Tool Observability and Audit

- Invocation records store opaque IDs, SHA-256 `input_digest` (never raw private input), `output_size_bytes`, timestamps, `failure_code`, `trace_id`, and `span_id`.
- Progress events are recorded in `sovereign_tool_invocation_events` with monotonic sequence numbers.
