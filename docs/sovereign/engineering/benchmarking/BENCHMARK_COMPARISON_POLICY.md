# Benchmark Comparison Policy

Two or more benchmark runs are eligible for side-by-side comparison only when:
1. All selected runs are in `completed` state.
2. All runs share the same `benchmark_definition_version` and `benchmark_suite`.
3. All runs share the same `runtime_adapter_id`.
4. All runs target the same `model_id` (unless variant comparison is explicitly enabled).
5. At least one valid non-`unavailable` metric exists per run.

Sovereign never computes a combined score and never labels a model or profile as "best".
