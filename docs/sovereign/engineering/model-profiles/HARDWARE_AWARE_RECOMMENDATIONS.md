# Hardware-Aware Recommendations Policy

**Phase 6, Step 34**

## 1. Advisory-Only Guarantee

`sovereign_backend.model_profiles.recommendations.generate_recommendation` produces explainable, advisory profile suggestions from the current hardware snapshot and model metadata. Recommendations are **never** silently applied or used to overwrite existing profiles; the user must explicitly review and apply them as a new profile.

## 2. Privacy & Persistence Rules

- Stored in `sovereign_model_profile_recommendations` with a 24-hour TTL (`RECOMMENDATION_TTL_HOURS = 24`) and bounded to at most 5 records per model.
- Raw hardware snapshots, serial numbers, and stable hardware fingerprints are **never** persisted.

## 3. Resource Tier Guidance

| Tier | Guidance |
|---|---|
| `constrained` | Caps suggested context (`<= 1024`) and CPU threads (`<= 4`); warns on tight memory |
| `standard` | Balanced defaults within available memory and half logical cores |
| `capable` | Allows larger contexts up to model limits when memory permits |
| `high-capacity` | Allows higher precision or larger variants when runtime support exists |
