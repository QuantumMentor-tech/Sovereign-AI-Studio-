# Trace and Span Contract

- Trace IDs, Span IDs, and Correlation IDs are opaque UUIDv4 values.
- Spans use the static registry of 20 `SPAN_KINDS` and 7 terminal states (`succeeded`, `failed`, `cancelled`, `timed-out`, `interrupted`, `blocked`, `unknown`).
