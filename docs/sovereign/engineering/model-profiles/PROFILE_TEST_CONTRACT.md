# Profile Test Contract

**Phase 6, Step 34**

## 1. Production Task

`models.test-profile` (version `1.0`) implemented in `sovereign_backend.tasks.model_profile_test.test_profile` and registered in `sovereign_backend.tasks.catalog.build_production_registry()`.

## 2. Execution Flow

1. Validate `profile_id` and `db_path` parameters; check cooperative cancellation.
2. Load active profile (rejects missing or `archived` profiles).
3. Evaluate compatibility against the `RuntimeCoordinator`'s verified adapter states (`incompatible` and `unknown` are rejected before execution).
4. Validate model source and construct bounded `RuntimeProfileOptions` from the profile's validated fields.
5. Execute one-shot local inference using the fixed smoke-test prompt (`_SMOKE_TEST_PROMPT = "Return the single word READY."`).
6. Respect cooperative cancellation and return safe status, timing, and warnings.

## 3. Privacy & Scope Boundaries

- No user-supplied prompt parameter is accepted.
- Neither the fixed smoke prompt nor the generated output is persisted to SQLite or written to logs.
