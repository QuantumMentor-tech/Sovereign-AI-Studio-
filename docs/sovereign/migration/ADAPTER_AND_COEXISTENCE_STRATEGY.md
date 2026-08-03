# Adapter and Coexistence Strategy

> **Status:** Confirmed for Phase 1 Step 6
> Adapters are conceptual definitions only. Implementation begins in Phase 15.

---

## 1. Three Execution Modes

During migration, three modes coexist for each ForgeMind subsystem.

### Legacy Mode

**Definition:** Runs original ForgeMind behavior directly. No Sovereign components involved.

**When active:** Before any Sovereign component for this subsystem exists, and as a fallback at any time.

**Behavior:** `python main.py --mode train` or `python -m src.train` run exactly as today.

**Test requirement:** Existing ForgeMind tests pass in legacy mode throughout migration.

---

### Adapter Mode

**Definition:** ForgeMind runs through a Sovereign-compatible adapter that wraps existing modules without modifying them.

**When active:** When Sovereign backend needs to invoke ForgeMind operations as structured jobs.

**Behavior:** Sovereign backend calls `ForgeMindTrainingAdapter.run_training_job(config)` which internally calls `train.run_training_loop()` with cancellation token support and structured progress events.

**Test requirement:** Adapter output matches legacy mode output (dual-run test).

---

### Native Sovereign Mode

**Definition:** A new Sovereign implementation handles the subsystem natively without calling ForgeMind modules.

**When active:** Only after:
1. Native implementation exists and passes all compatibility tests
2. Dual-run comparison shows no unexplained differences
3. Project owner approves cutover

**Behavior:** Sovereign training service handles the job without ForgeMind modules.

**Test requirement:** Native mode produces results within defined tolerance of adapter mode.

---

## 2. Mode Selection

Mode must be **explicit**. No subsystem silently selects a new implementation.

Feature flags control mode selection during development:

```
SOVEREIGN_TRAINING_MODE = "legacy" | "adapter" | "native"  (default: "legacy")
SOVEREIGN_INFERENCE_MODE = "legacy" | "adapter" | "native"  (default: "legacy")
SOVEREIGN_DIAGNOSTICS_MODE = "legacy" | "adapter" | "native"  (default: "legacy")
```

These flags are documented, have owners, and have expiration criteria (when native mode passes Gate E for that subsystem, the legacy and adapter options are scheduled for deprecation).

---

## 3. Conceptual Adapters

The following adapters are defined here as concepts. They are **not implemented in Step 6**.
Implementation begins in **Phase 15** (Model Lab Integration, Wave 13).

### ForgeMindCliAdapter

Wraps ForgeMind CLI commands for Sovereign job dispatch.
- Input: Sovereign job request with config and parameters
- Output: Structured result with progress events and cancellation support
- Test: Output matches `python main.py` direct invocation

### ForgeMindConfigAdapter

Reads legacy JSON config files and produces Sovereign-compatible config objects.
- Input: Path to legacy JSON config file
- Output: Structured config dict with schema version annotation
- Test: Round-trip (read legacy → produce Sovereign config → validate required fields)

### ForgeMindDatasetAdapter

Exposes ForgeMind dataset pipeline as a Sovereign job.
- Input: Sovereign dataset job request
- Output: Job progress events + registered artifact paths
- Test: Output matches direct `src/data_prep.py` invocation

### ForgeMindTokenizerAdapter

Exposes tokenizer operations (train, load, encode, decode) as Sovereign service calls.
- Input: Tokenizer operation request
- Output: Tokenizer artifact reference or token ID list
- Test: Encode/decode round-trip matches legacy `src/tokenizer_io.py`

### ForgeMindTrainingAdapter

Exposes training loop as a cancellable Sovereign job.
- Input: Training config, checkpoint path (optional), cancellation token
- Output: Progress events, checkpoint artifacts on completion or checkpoint save
- Test: Resume behavior matches legacy `src/train.py` resume semantics

### ForgeMindCheckpointAdapter

Exposes checkpoint save/load/validate operations.
- Input: Checkpoint operation request with `weights_only=True` enforcement
- Output: Checkpoint payload or artifact reference
- Test: Loaded checkpoint produces same model shape and forward output

### ForgeMindInferenceAdapter

Exposes generation as a streaming Sovereign job.
- Input: Inference config, prompt, sampling parameters
- Output: Token stream, completion report
- Test: Deterministic output matches legacy with same seed

### ForgeMindDiagnosticsAdapter

Exposes diagnostics operations as structured service calls.
- Input: Diagnostics operation type
- Output: Structured status dict (not Rich console output)
- Test: Status fields match legacy dashboard output for same inputs
- Note: Must handle `run_deep_health_checks` NameError gracefully

### ForgeMindReleaseAdapter

Exposes release preparation check as a structured Sovereign service call.
- Input: Release check request
- Output: Structured release status dict
- Test: Fields match legacy `src/release_prep.py` output

---

## 4. Adapter Rules

All adapters must follow these rules:

| Rule | Detail |
|---|---|
| Thin wrappers | Adapters do not contain business logic; they translate interfaces |
| No duplicated logic | Adapter calls existing ForgeMind functions; does not copy them |
| Structured inputs and outputs | All inputs and outputs are typed (Pydantic-compatible) |
| Versioned contracts | Adapter input/output schemas have explicit versions |
| Clear error translation | ForgeMind exceptions mapped to Sovereign error types |
| Cancellation where possible | Adapters wrap ForgeMind operations with cancellation tokens |
| Audit metadata | Every adapter invocation records an audit event |
| No secret leakage | Adapters must not log API keys, credentials, or private prompts |
| Legacy remains testable | ForgeMind modules can still be tested directly without the adapter |

---

## 5. Adapter-to-Native Transition

A subsystem moves from Adapter Mode to Native Sovereign Mode only when:

1. Native implementation exists
2. Native implementation passes all adapter-equivalent tests
3. Dual-run shows native matches adapter output within defined tolerance
4. Security review approves the transition
5. Project owner approves
6. Feature flag is set to `"native"` in development builds
7. Rollback to adapter mode is tested and confirmed working

The adapter is deprecated but not removed until the rollback period ends.
