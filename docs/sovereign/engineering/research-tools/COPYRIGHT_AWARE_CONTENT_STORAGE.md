# Copyright-Aware Content Storage

- Complete webpage bodies are **not** persisted in SQLite by default.
- Evidence excerpts are bounded to **1,000 characters** per item and **10,000 characters** total per source.
- Response bodies during retrieval are bounded to **5 MiB**, and extracted readable text is bounded to **1 MiB**.
