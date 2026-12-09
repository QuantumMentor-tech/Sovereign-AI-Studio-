# Quantization and Model Profile Management

**Phase 6 Step 34**

## Overview

Step 34 adds persistent model families, quantization variant metadata, reusable runtime profiles, hardware-aware recommendations, memory estimation, and profile testing.

## Key Constraints

- **No quantization execution** — detects and records existing quantization only
- **No model file modification** — purely metadata management
- **No benchmarking** — advisory guidance only
- **Recommendations require user approval** — never auto-applied
- **No hardware fingerprint** — recommendations use snapshot but create no identity
- **One active default profile per model** — enforced transactionally
- **No hard deletion** — archive only

## Quantization Confidence

| Level | Source |
|-------|--------|
| `verified` | GGUF tensor header metadata |
| `reported` | Package config/manifest |
| `inferred` | Filename pattern matching |
| `unknown` | Insufficient evidence |

## Profile Hard Limits

| Field | Min | Max |
|-------|-----|-----|
| context_size | 256 | 131,072 |
| cpu_threads | 1 | 256 |
| batch_size | 1 | 4,096 |
| gpu_offload_layers | 0 | 1,024 |
| execution_timeout | 10s | 600s |

## Architecture

```
Renderer → window.sovereign.modelProfiles.* (19 methods)
Preload  → 19 IPC channels (model-profiles:*)
Electron → BackendModelProfileClient → Backend HTTP
Backend  → ModelProfileService → repository → SQLite (migration v9)
           → RecommendationEngine (advisory, no fingerprint)
           → CompatibilityEvaluator
           → MemoryEstimator (conservative estimates)
```

## Desktop Experience

- Quantization provenance and exact reported-label correction are available only for model records.
- Model families can be created and assigned without exposing local paths.
- Profiles support create, edit, duplicate, default, archive, and restore workflows.
- Compatibility must be known and compatible before a profile test can run.
- Recommendations remain draft values until the user explicitly applies them.
- Memory estimates are labeled as advisory and never presented as guarantees.
