# Observability Event Schema

- Monotonic `sequence_number` per `trace_id` (`UNIQUE(trace_id, sequence_number)`).
- Max safe summary: `1000` chars; max attributes: `50`; max key: `80` chars; max string value: `1000` chars; max serialized event: `64 KiB`.
- Strict `ALLOWED_ATTRIBUTE_KEYS` allowlist.
