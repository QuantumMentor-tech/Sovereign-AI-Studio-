# Model Family and Variant Architecture

**Phase 6, Step 34**

## 1. Overview

A **model family** groups related local variants of the same logical model (e.g., multiple GGUF quantizations or F16/Q4 packages). Family membership is never auto-assigned silently from similar filenames; users explicitly create families and assign variants.

## 2. Database Tables (Migration v9)

Defined in `v0009_quantization_model_profiles.py`:

- `sovereign_model_families`: `family_id`, `project_id`, `name`, `description`, `architecture_hint`, `parameter_count`, `revision`, `created_at`, `updated_at`.
- `sovereign_model_variants`: `variant_id`, `family_id`, `model_id` (`UNIQUE`), `quantization`, `quantization_original_label`, `quantization_confidence`, `runtime_compatibility_json`, `revision`, `created_at`, `updated_at`.

## 3. Invariants

- One `sovereign_models` record maps to at most one `sovereign_model_variants` record (`model_id` is `UNIQUE`) and belongs to at most one family.
- Private model filesystem paths remain exclusively in `sovereign_model_sources` and are never exposed in family or variant responses.
- Variant comparison (`VariantComparison` UI) displays only safe metadata: quantization, file size, parameter count, context length, runtime compatibility, availability, estimated memory range, and metadata confidence. No benchmark quality rankings are claimed.
