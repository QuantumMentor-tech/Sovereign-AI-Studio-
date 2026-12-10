# Compatible Provider Protocol Contract

- Fixed paths: `/v1/models`, `/v1/chat/completions`.
- Bearer token authentication only; no custom headers, no raw request bodies, no arbitrary templates.
- Strict request field allowlist (`model`, `messages`, `stream`, `max_tokens`, `temperature`, `top_p`, `stop`, `seed`, `response_format`).
- Explicit model allowlist required; empty allowlist rejects generation.
- Rejects HTML responses and unexpected multiple choices.
