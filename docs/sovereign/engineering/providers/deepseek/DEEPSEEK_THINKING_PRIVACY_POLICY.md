# DeepSeek Thinking & Reasoning-Content Privacy Policy

- Raw `reasoning_content` (and streaming `delta.reasoning_content`) is detected to set `reasoning_used: true` and immediately discarded.
- Raw reasoning content is never displayed, persisted, logged, exported, forwarded in multi-turn history, or exposed via IPC.
- When `thinking_mode == "enabled"`, sampling parameters (`temperature`, `top_p`) are omitted.
- Provider-reported `completion_tokens_details.reasoning_tokens` is recorded in sanitized usage metadata when available.
