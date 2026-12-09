# Quantization Metadata Contract

**Phase 6, Step 34**

## 1. Scope

Step 34 tracks and normalizes existing quantization metadata for registered local models. It does **not** quantize weights, convert model formats, download quantization tools, or modify model files.

## 2. Canonical Vocabulary

`sovereign_backend.model_profiles.quantization.KNOWN_QUANTIZATIONS` recognizes and preserves canonical capitalization for:

- `F32`, `F16`, `BF16`
- `Q8_0`, `Q6_K`, `Q5_K_M`, `Q5_K_S`, `Q4_K_M`, `Q4_K_S`, `Q4_0`, `Q3_K_M`, `Q2_K`
- `IQ4_XS`, `IQ3_M`, `IQ2_XXS`
- `unknown` (fallback when unrecognized, preserving safe `quantization_original_label` when available)

## 3. Confidence Levels

| Confidence | Meaning |
|---|---|
| `verified` | Derived from verified GGUF tensor/header metadata |
| `reported` | Derived from reported package config or manifest metadata |
| `inferred` | Derived from filename pattern matching (`detect_from_filename`) |
| `unknown` | Insufficient metadata or unrecognized format |

## 4. Detection Precedence

`detect_from_metadata(metadata, filename)` enforces:

1. Verified model metadata
2. Reported package metadata
3. Filename suffix inference (`inferred`)
4. `unknown`

Verified quantization metadata is never overwritten by filename heuristics. Users may update inferred or unknown labels via `PUT /api/v1/models/{model_id}/variant`.
