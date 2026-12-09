# Memory Estimation Policy

**Phase 6, Step 34**

## 1. Conservative Estimation

`sovereign_backend.model_profiles.memory_estimation.estimate_memory` provides conservative memory bounds (`estimated_minimum_bytes`, `estimated_recommended_bytes`, `confidence`, and explicit `assumptions`) and never presents estimates as guarantees.

## 2. Estimation Rules

- **Missing model size**: Returns `confidence = "unknown"` with an explicit assumption explaining that size is unavailable.
- **GGUF packages**: Uses file size as weight-memory baseline, adds 15% runtime overhead (`_GGUF_RUNTIME_OVERHEAD = 1.15`), adds an FP16 KV-cache estimate bounded by layer count, hidden width, and `min(context_size, model_context_length)`, and applies a 10% uncertainty buffer (`_CONTEXT_UNCERTAINTY = 1.10`).
- **Transformers / SafeTensors packages**: Uses package size/parameter metadata with 25% loading/runtime overhead (`_TRANSFORMERS_OVERHEAD = 1.25`) plus KV-cache and uncertainty buffer.
- **Unknown package kinds**: Uses conservative file-size baseline with `confidence = "inferred"`.
