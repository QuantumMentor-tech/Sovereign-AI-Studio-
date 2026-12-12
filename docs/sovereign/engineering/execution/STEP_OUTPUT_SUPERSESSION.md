# Step Output Limits and Supersession

- Max single step output: `512 KiB` (`524,288` bytes)
- Max outputs per run: `50`
- Max total output bytes per run: `4 MiB` (`4,194,304` bytes)
- High-confidence credential patterns are redacted before persistence, and SHA-256 digests are stored.
- Re-executing a step supersedes prior active outputs via `superseded_by_output_id` and `is_active = 0`.
