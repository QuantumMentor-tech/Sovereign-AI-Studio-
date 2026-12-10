# Gemini Message and Parameter Mapping

- `system_instruction` (and any `system` role messages) -> top-level `systemInstruction.parts[0].text`.
- `user` -> `contents[].role = "user"`; `assistant` -> `contents[].role = "model"`.
- Only `text` content is accepted; unsupported roles or non-text content are rejected before outbound HTTP.
- `generationConfig` maps `maxOutputTokens`, `temperature`, `topP`, `topK`, `stopSequences` (max 5), `seed`, and `responseMimeType: "application/json"`.
