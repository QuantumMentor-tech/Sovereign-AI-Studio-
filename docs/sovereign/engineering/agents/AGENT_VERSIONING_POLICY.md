# Agent & Skill Versioning Policy (Step 46)

- Semantic versions (`major.minor.patch`) for `manifest_version` and `implementation_version`.
- Released built-in versions are immutable and verified by SHA-256 checksum (`manifest_checksum`) on startup; any checksum mismatch fails registry health.
