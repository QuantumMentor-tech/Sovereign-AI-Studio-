# Generation Preset Contract

**Phase 6, Step 35**

## 1. Fields & Approved Limits

- `temperature`: `0.0` to `2.0`
- `top_p`: `> 0.0` and `<= 1.0`
- `top_k`: `0` to `500`
- `repetition_penalty`: `0.5` to `2.0`
- `maximum_new_tokens`: `1` to `2,048`
- `seed`: `null` or `0` to `2,147,483,647`
- `stop_sequences`: max 8 items, each 1–128 characters

## 2. Adapter Compatibility

`evaluate_preset_compatibility` reports per-parameter compatibility (`supported`, `partially-supported`, `unsupported`, `unknown`) across all 7 parameters (`temperature`, `top_p`, `top_k`, `repetition_penalty`, `maximum_new_tokens`, `seed`, `stop_sequences`). Presets are never mutated automatically; unsupported parameters block generation with safe warnings.
