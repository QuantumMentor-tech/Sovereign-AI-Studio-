# Task Decomposition Architecture (Step 45)

1. Verify task request is classified, not `unsupported`, and not `clarification-required`.
2. Select deterministic template (`coding`, `writing`, `research`, `business-communication`, `seo-marketing`, `model-development`, `dataset-work`) or optional local-model proposal (schema-constrained, skipped if secret findings exist).
3. Normalize UUIDs, sequence hints, input bindings, expected outputs, risk levels, and human checkpoints.
4. Validate DAG, limits, and policies before human review.
